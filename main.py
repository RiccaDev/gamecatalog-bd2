import os
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from getpass import getpass

import mysql.connector
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import MongoClient
from pymongo.errors import PyMongoError, OperationFailure

from integracao import combinar_relatorio


CONSULTA_JOGOS = '''
    SELECT j.id, j.titulo, j.preco, d.nome AS desenvolvedora,
           c.nome AS categoria
    FROM jogos j
    JOIN desenvolvedoras d ON j.id_desenvolvedora = d.id
    JOIN categorias c ON j.id_categoria = c.id
    ORDER BY j.id
'''


def consultar(sql, comando, parametros=()):
    with sql.cursor(dictionary=True) as cursor:
        cursor.execute(comando, parametros)
        return cursor.fetchall()


def executar(sql, comando, parametros=()):
    with sql.cursor() as cursor:
        cursor.execute(comando, parametros)
        return cursor.rowcount


def mostrar(registros):
    registros = list(registros)
    if not registros:
        print('Nenhum registro encontrado.')
    for registro in registros:
        print(' | '.join(f'{chave}: {valor}' for chave, valor in registro.items()))


def texto(mensagem):
    valor = input(mensagem).strip()
    if not valor:
        raise ValueError('O campo não pode ficar vazio.')
    return valor


def inteiro(mensagem):
    valor = int(input(mensagem))
    if not 1 <= valor <= 2147483647:
        raise ValueError('Informe um inteiro positivo válido.')
    return valor


def ler_preco():
    try:
        preco = Decimal(input('Preço: R$ ').replace(',', '.'))
        if not preco.is_finite() or preco < 0 or preco > Decimal('99999999.99'):
            raise ValueError('Preço fora do intervalo permitido.')
        if preco != preco.quantize(Decimal('0.01')):
            raise ValueError('O preço deve ter até duas casas decimais.')
        return preco
    except InvalidOperation:
        raise ValueError('Preço inválido.') from None


def jogo_existe(sql, jogo_id):
    return bool(consultar(sql, 'SELECT id FROM jogos WHERE id = %s', (jogo_id,)))


def menu_crud():
    print('\n1. Cadastrar | 2. Listar | 3. Alterar | 4. Excluir | 0. Voltar')
    return input('Opção: ').strip()


def informar_alteracao(total):
    print('Operação concluída.' if total else 'Nenhum registro alterado ou encontrado.')


def gerenciar_nomes(sql, tabela):
    # Os nomes das tabelas são fixos no programa, não são digitados pelo usuário.
    if tabela not in ('desenvolvedoras', 'categorias'):
        raise ValueError('Tabela inválida.')
    while True:
        print(f'\n--- {tabela.upper()} ---')
        opcao = menu_crud()
        try:
            if opcao == '1':
                nome = texto('Nome: ')
                executar(sql, f'INSERT INTO {tabela} (nome) VALUES (%s)', (nome,))
                print('Cadastro realizado.')
            elif opcao == '2':
                mostrar(consultar(sql, f'SELECT * FROM {tabela} ORDER BY id'))
            elif opcao == '3':
                ident = inteiro('ID: ')
                nome = texto('Novo nome: ')
                informar_alteracao(executar(sql, f'UPDATE {tabela} SET nome = %s WHERE id = %s', (nome, ident)))
            elif opcao == '4':
                ident = inteiro('ID: ')
                informar_alteracao(executar(sql, f'DELETE FROM {tabela} WHERE id = %s', (ident,)))
            elif opcao == '0':
                return
            else:
                print('Opção inválida.')
        except (ValueError, mysql.connector.Error) as erro:
            print('Erro:', erro)


def dados_jogo(sql):
    titulo = texto('Título: ')
    preco = ler_preco()
    print('Desenvolvedoras:')
    mostrar(consultar(sql, 'SELECT * FROM desenvolvedoras ORDER BY id'))
    desenvolvedora = inteiro('ID da desenvolvedora: ')
    print('Categorias:')
    mostrar(consultar(sql, 'SELECT * FROM categorias ORDER BY id'))
    categoria = inteiro('ID da categoria: ')
    return titulo, preco, desenvolvedora, categoria


def gerenciar_jogos(sql, avaliacoes):
    while True:
        print('\n--- JOGOS ---')
        opcao = menu_crud()
        try:
            if opcao == '1':
                executar(sql, '''INSERT INTO jogos (titulo, preco, id_desenvolvedora, id_categoria)
                                 VALUES (%s, %s, %s, %s)''', dados_jogo(sql))
                print('Jogo cadastrado.')
            elif opcao == '2':
                mostrar(consultar(sql, CONSULTA_JOGOS))
            elif opcao == '3':
                ident = inteiro('ID do jogo: ')
                dados = dados_jogo(sql)
                informar_alteracao(executar(sql, '''UPDATE jogos SET titulo = %s, preco = %s,
                    id_desenvolvedora = %s, id_categoria = %s WHERE id = %s''', (*dados, ident)))
            elif opcao == '4':
                ident = inteiro('ID do jogo: ')
                if avaliacoes.find_one({'jogo_id': ident}):
                    print('Exclua as avaliações desse jogo antes de excluí-lo.')
                else:
                    informar_alteracao(executar(sql, 'DELETE FROM jogos WHERE id = %s', (ident,)))
            elif opcao == '0':
                return
            else:
                print('Opção inválida.')
        except (ValueError, mysql.connector.Error, PyMongoError) as erro:
            print('Erro:', erro)


def dados_avaliacao():
    return {
        'usuario': input('Usuário (3 a 20 letras, números ou _): ').strip(),
        'nota': int(input('Nota (1 a 5): ')),
        'comentario': input('Comentário: ').strip()
    }


def gerenciar_avaliacoes(sql, avaliacoes):
    while True:
        print('\n--- AVALIAÇÕES ---')
        opcao = menu_crud()
        try:
            if opcao == '1':
                mostrar(consultar(sql, CONSULTA_JOGOS))
                jogo_id = inteiro('ID do jogo: ')
                if not jogo_existe(sql, jogo_id):
                    raise ValueError('Jogo não encontrado no MySQL.')
                documento = {'jogo_id': jogo_id, **dados_avaliacao(), 'data': datetime.now(timezone.utc)}
                resultado = avaliacoes.insert_one(documento)
                print('Avaliação cadastrada:', resultado.inserted_id)
            elif opcao == '2':
                jogo_id = inteiro('ID do jogo: ')
                mostrar(avaliacoes.find({'jogo_id': jogo_id}))
            elif opcao == '3':
                ident = ObjectId(input('ID da avaliação: ').strip())
                resultado = avaliacoes.update_one({'_id': ident}, {'$set': dados_avaliacao()})
                informar_alteracao(resultado.modified_count)
            elif opcao == '4':
                ident = ObjectId(input('ID da avaliação: ').strip())
                informar_alteracao(avaliacoes.delete_one({'_id': ident}).deleted_count)
            elif opcao == '0':
                return
            else:
                print('Opção inválida.')
        except (ValueError, InvalidId, mysql.connector.Error, PyMongoError) as erro:
            print('Erro:', erro)


def relatorio(sql, avaliacoes):
    jogos = consultar(sql, CONSULTA_JOGOS)
    medias = avaliacoes.aggregate([
        {'$match': {'jogo_id': {'$in': [jogo['id'] for jogo in jogos]}}},
        {'$group': {'_id': '$jogo_id', 'media': {'$avg': '$nota'}, 'total': {'$sum': 1}}}
    ])
    for jogo in combinar_relatorio(jogos, medias):
        if jogo['media'] is None:
            jogo['media'] = 'Sem avaliações'
        mostrar([jogo])
    if not jogos:
        print('Nenhum jogo cadastrado.')


def testar_validacao(sql, avaliacoes):
    jogos = consultar(sql, 'SELECT id FROM jogos ORDER BY id LIMIT 1')
    if not jogos:
        print('Cadastre um jogo antes de testar.')
        return
    documento = {
        'jogo_id': jogos[0]['id'], 'usuario': 'usuario invalido!',
        'nota': 5, 'comentario': 'Teste de regex', 'data': datetime.now(timezone.utc)
    }
    print('Tentando inserir:', documento)
    try:
        resultado = avaliacoes.insert_one(documento)
    except OperationFailure as erro:
        if erro.code == 121:
            print('Documento rejeitado pelo MongoDB (código 121). Validação funcionando.')
            print(erro)
        else:
            raise
    else:
        avaliacoes.delete_one({'_id': resultado.inserted_id})
        print('ATENÇÃO: o documento inválido foi aceito. Confira o script MongoDB.')


def main():
    sql = None
    mongo = None
    try:
        senha = os.getenv('MYSQL_PASSWORD')
        if senha is None:
            senha = getpass('Senha do MySQL: ')
        sql = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', '127.0.0.1'),
            port=int(os.getenv('MYSQL_PORT', '3306')),
            user=os.getenv('MYSQL_USER', 'root'), password=senha,
            database='gamecatalog', autocommit=True, connection_timeout=5
        )
        print('MySQL conectado.')
        mongo = MongoClient(os.getenv('MONGO_URI', 'mongodb://127.0.0.1:27017'), serverSelectionTimeoutMS=5000)
        mongo.admin.command('ping')
        banco = mongo['gamecatalog']
        if 'avaliacoes' not in banco.list_collection_names():
            print('Execute bancos/mongodb.js antes de iniciar a aplicação.')
            return
        avaliacoes = banco['avaliacoes']
        print('MongoDB conectado.')
        while True:
            print('\n========= GAMECATALOG =========')
            print('1. Gerenciar desenvolvedoras\n2. Gerenciar categorias\n3. Gerenciar jogos')
            print('4. Gerenciar avaliações\n5. Relatório integrado dos jogos\n6. Testar validação do MongoDB\n0. Sair')
            opcao = input('Escolha uma opção: ').strip()
            try:
                if opcao == '1':
                    gerenciar_nomes(sql, 'desenvolvedoras')
                elif opcao == '2':
                    gerenciar_nomes(sql, 'categorias')
                elif opcao == '3':
                    gerenciar_jogos(sql, avaliacoes)
                elif opcao == '4':
                    gerenciar_avaliacoes(sql, avaliacoes)
                elif opcao == '5':
                    relatorio(sql, avaliacoes)
                elif opcao == '6':
                    testar_validacao(sql, avaliacoes)
                elif opcao == '0':
                    break
                else:
                    print('Opção inválida.')
            except (ValueError, mysql.connector.Error, PyMongoError) as erro:
                print('Erro:', erro)
    except (mysql.connector.Error, PyMongoError, ValueError) as erro:
        print('Erro ao iniciar:', erro)
    except (KeyboardInterrupt, EOFError):
        print('\nEncerrando.')
    finally:
        if sql is not None:
            sql.close()
        if mongo is not None:
            mongo.close()


if __name__ == '__main__':
    main()
