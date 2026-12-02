# Roteiro de apresentação e teste manual

## 1. Preparar dados

Inicie a aplicação. Confirme as mensagens `MySQL conectado.` e `MongoDB conectado.`.

- Menu 1: cadastre a desenvolvedora `Rockstar Games`; liste para conferir o ID.
- Menu 2: cadastre a categoria `Ação`; liste para conferir o ID.
- Menu 3: cadastre `GTA V`, preço `99.90`, usando os IDs anteriores. Liste os jogos para mostrar o JOIN.
- Menu 4: cadastre duas avaliações para o ID de GTA V: usuário `player01`, nota `5`, comentário `Ótimo jogo`; e usuário `player02`, nota `3`, comentário `Boa campanha`.
- Menu 5: confirme que GTA V aparece com média 4.0 e duas avaliações (se o banco estava vazio). Cadastre também um jogo sem avaliações e confira que ele permanece no relatório.

## 2. Demonstrar CRUD nos dois bancos

Use os submenus 1, 2 e 3 para criar, listar, alterar e excluir registros. Para excluir categorias e desenvolvedoras, use registros sem jogos vinculados. Para testar exclusão de um jogo, crie um jogo temporário sem avaliações.

No menu 4, liste as avaliações do jogo, copie o `_id` de uma delas e altere a nota ou comentário. Confira o relatório novamente. Exclua uma avaliação pelo `_id` e confirme que ela sumiu e a média foi atualizada. Tente excluir um jogo que ainda tenha uma avaliação: a aplicação deve impedir a exclusão.

## 3. Demonstrar a validação do MongoDB

Use o menu 6. Ele envia um documento com um usuário inválido (`usuario invalido!`) diretamente à coleção. O MongoDB deve rejeitar a escrita com o erro 121. Isso comprova que a validação acontece no banco, e não apenas no Python.

No menu 4, teste também nota 6 e comentário vazio: o MongoDB deve rejeitar os dois. Para validar o tipo e campos obrigatórios, no mongosh, use um ID de jogo que exista no MySQL (troque 1 se necessário):

```js
use gamecatalog
// Nota como texto (tipo incorreto):
db.avaliacoes.insertOne({jogo_id: NumberInt(1), usuario: 'player03', nota: '5', comentario: 'Teste', data: new Date()})
// Campo comentario ausente:
db.avaliacoes.insertOne({jogo_id: NumberInt(1), usuario: 'player03', nota: NumberInt(5), data: new Date()})
```

Os dois documentos devem ser rejeitados. Em uma base nova sem dados, primeiro cadastre o jogo conforme o passo 1.

## 4. Mostrar os bancos reais

No MySQL:

```sql
USE gamecatalog;
SHOW TABLES;
SHOW CREATE TABLE jogos;
SELECT j.titulo, d.nome AS desenvolvedora, c.nome AS categoria
FROM jogos j
JOIN desenvolvedoras d ON j.id_desenvolvedora = d.id
JOIN categorias c ON j.id_categoria = c.id;
```

No mongosh:

```js
use gamecatalog
db.avaliacoes.find()
db.getCollectionInfos({name: 'avaliacoes'})[0].options.validator
db.avaliacoes.getIndexes()
db.avaliacoes.find({jogo_id: NumberInt(1)}).explain('executionStats')
```

Em uma coleção pequena, o otimizador pode escolher uma varredura completa. Para demonstrar o caminho do índice explicitamente, use `db.avaliacoes.find({jogo_id: NumberInt(1)}).hint('idx_jogo_id').explain('executionStats')`.

## 5. Explicação oral

“Meu trabalho é um catálogo de jogos. No MySQL eu armazeno os jogos, categorias e desenvolvedoras, porque os dados têm relações definidas por chaves estrangeiras. No MongoDB eu armazeno as avaliações, que são documentos. O ID do jogo relaciona as avaliações ao cadastro do MySQL. Quando gero o relatório, a aplicação faz um JOIN no MySQL, calcula a média das notas no MongoDB e junta os resultados em Python. Também configurei uma validação no MongoDB que exige os campos, valida seus tipos, limita a nota e verifica o nome de usuário com uma expressão regular. O índice está no ID do jogo para facilitar as buscas pelas avaliações daquele jogo.”

## 6. Perguntas que podem aparecer

- **Por que dois bancos?** O MySQL garante relações entre entidades; o MongoDB armazena documentos de avaliações com possibilidade de evolução de campos. Ambos são usados pelo relatório.
- **O que é JSON Schema?** Regras de estrutura e valores verificadas pelo MongoDB durante a escrita.
- **O que é pattern?** Regra de texto baseada em expressão regular; `^` e `$` delimitam a string, `[A-Za-z0-9_]` define caracteres permitidos e `{3,20}` limita a quantidade.
- **Qual a função do índice?** Melhorar consultas filtradas por `jogo_id`; índices custam espaço e manutenção.
- **Por que JOIN?** A tabela jogos guarda IDs; o JOIN obtém nomes da categoria e da desenvolvedora.
- **O que acontece com um jogo sem avaliações?** Aparece no relatório com zero avaliações e sem média.
- **O que é CRUD?** Criar, consultar, atualizar e excluir. No MySQL, INSERT, SELECT, UPDATE e DELETE; no MongoDB, insert_one, find, update_one e delete_one.
- **Existe uma FOREIGN KEY entre MySQL e MongoDB?** Não. A ligação é pelo ID, verificada na aplicação.
- **Como mudar a nota máxima?** Alterar `maximum` no script MongoDB, executar novamente o script e ajustar o texto do menu. Documentos antigos não são revalidados retroativamente, então também é preciso conferir dados existentes.
