# GameCatalog — Banco de Dados II

## Integrante

Ricardo Steinmetz Scherdien (RiccaDev) — trabalho individual.

## Tema

Sistema de catálogo de jogos e avaliações de jogadores. A aplicação de terminal permite cadastrar, consultar, alterar e excluir desenvolvedoras, categorias, jogos e avaliações, além de exibir um relatório integrado.

- Linguagem: Python 3.10 ou superior.
- Banco relacional: MySQL 8.0.16 ou superior.
- Banco não relacional: MongoDB (Community Server ou Atlas).

## Modelo ER

![Modelo ER](docs/modelo-er.png)

Cada jogo tem uma desenvolvedora e uma categoria. Uma desenvolvedora ou categoria pode estar associada a zero ou vários jogos. As chaves estrangeiras impedem referências a registros inexistentes.

## Como executar

Pré-requisitos: Python, MySQL em execução, MongoDB em execução (ou acesso ao Atlas), cliente `mysql` e `mongosh`. Abra um terminal na pasta do projeto.

### 1. Criar o banco relacional

Entre no MySQL:

```sh
mysql -u root -p
```

Dentro do monitor do MySQL, execute (a partir da pasta do projeto):

```sql
SOURCE bancos/mysql.sql;
SHOW TABLES;
EXIT;
```

O script cria o banco `gamecatalog` e suas três tabelas sem apagar os registros existentes. Para um usuário diferente de root, substitua o nome no comando e conceda previamente as permissões necessárias ao banco.

### 2. Criar a coleção no MongoDB

Para um servidor local, execute:

```sh
mongosh "mongodb://127.0.0.1:27017" bancos/mongodb.js
```

Para Atlas, use a URI da sua conexão no lugar da URI local (não inclua credenciais no GitHub). O usuário do MongoDB precisa ter permissões para criar/modificar a coleção, criar o índice e realizar operações nos documentos.

O script cria ou atualiza a validação da coleção `avaliacoes` e cria o índice `idx_jogo_id`. Não apaga documentos existentes.

### 3. Instalar dependências

No Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

No Linux/macOS:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 4. Iniciar a aplicação

No Windows:

```powershell
.\.venv\Scripts\python.exe main.py
```

No Linux/macOS:

```sh
.venv/bin/python main.py
```

Informe a senha do MySQL quando solicitado. A aplicação usa por padrão o usuário `root`, host `127.0.0.1`, porta `3306` e MongoDB local na porta `27017`. Para outro ambiente, configure as variáveis de ambiente `MYSQL_USER`, `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_PASSWORD` (opcional, se não informada é solicitada no terminal) e `MONGO_URI`. Exemplo no PowerShell:

```powershell
$env:MYSQL_USER = 'meu_usuario'
$env:MONGO_URI = 'mongodb://127.0.0.1:27017'
.\.venv\Scripts\python.exe main.py
```

Não publique senhas ou URIs com credenciais. O uso de root é apenas para o ambiente local acadêmico.

## Utilização dos dois bancos

### MySQL

Armazena os dados estruturados de desenvolvedoras, categorias e jogos, pois esses registros têm relações bem definidas e precisam de integridade referencial. A consulta de jogos utiliza JOIN para obter os nomes da desenvolvedora e da categoria. Os valores das consultas são enviados como parâmetros ao driver.

### MongoDB

Armazena avaliações individuais, que são documentos independentes e podem evoluir com campos adicionais, como informações da experiência do jogador. Uma avaliação contém `jogo_id`, `usuario`, `nota`, `comentario` e `data`. O campo `jogo_id` guarda o ID do jogo no MySQL.

A coleção utiliza `$jsonSchema`, campos obrigatórios, tipos BSON, nota entre 1 e 5, comentário de 1 a 500 caracteres e a expressão regular `^[A-Za-z0-9_]{3,20}$`. A regex permite apenas letras sem acentos, números e sublinhado, com 3 a 20 caracteres.

O índice `idx_jogo_id` foi criado em `jogo_id`, pois as avaliações são consultadas pelo ID do jogo. O índice pode reduzir a necessidade de examinar toda a coleção nessas buscas. Tem custo de armazenamento e manutenção nas escritas; não garante que o otimizador o use em todas as consultas.

### Integração

A opção 5 consulta os jogos e seus relacionamentos no MySQL, calcula média e quantidade de avaliações por `jogo_id` usando `$group`, `$avg` e `$sum` no MongoDB e combina os resultados em Python. Jogos sem avaliações também aparecem no relatório.

O vínculo entre os bancos é lógico, não uma chave estrangeira: a aplicação verifica a existência do jogo antes de criar uma avaliação e impede excluir um jogo que ainda tenha avaliações. Esse controle foi projetado para uma execução individual pelo terminal; não constitui uma transação distribuída nem impede inconsistências produzidas por alterações diretas nos bancos ou processos concorrentes.

## Demonstração

Consulte [o roteiro de apresentação](docs/apresentacao.md) para criar registros, demonstrar CRUD, integração, validação e índice.

## Testes

```sh
python -m unittest discover -s tests -v
```

Os testes unitários verificam a combinação dos resultados (médias, contagem, jogos sem avaliações, associação pelo ID e lista vazia). Eles não substituem o teste dos dois servidores reais.

## Referência

[Enunciado da atividade](https://github.com/gladimircc/bd2).
