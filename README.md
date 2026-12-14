# Consulta de vínculos CLT

API em FastAPI que simula uma consulta de vínculos trabalhistas por CPF. Você informa o CPF e ela devolve os dados da pessoa e de cada vínculo dela: empresa, admissão, remuneração, margens, elegibilidade e saldo do FGTS.

Os dados vêm de um PostgreSQL que você mesmo cria e preenche. A API não tem login, então use só dados fictícios e rode na sua máquina.

## O que você precisa

- **PostgreSQL** instalado e rodando (qualquer versão recente).
- **pgAdmin** ou **psql** para rodar os arquivos SQL. O pgAdmin vem junto no instalador do PostgreSQL para Windows.
- **Python 3.13** ou **Docker**. Escolha um dos dois para rodar a API.

Todos os comandos abaixo partem da pasta do projeto. No Windows, use o PowerShell.

## Passo 1: criar o usuário e o banco

O arquivo [sql/01_criar_banco.sql](sql/01_criar_banco.sql) cria o usuário `usuario_local` com a senha `senha_local` e o banco `consulta_vinculo`, que pertence a esse usuário. Se quiser outra senha, troque no arquivo antes de rodar e use a mesma no `.env` (passo 2).

Esse passo precisa de um usuário administrador do PostgreSQL, normalmente o `postgres`.

### Pelo pgAdmin

1. Conecte no servidor com o usuário `postgres`.
2. No menu da esquerda, abra **Databases**, clique com o botão direito em **postgres** e escolha **Query Tool**.
3. Abra o arquivo `sql/01_criar_banco.sql` (ícone de pasta na barra da Query Tool) ou cole o conteúdo dele.
4. Selecione só a linha do `CREATE ROLE` e aperte **F5**.
5. Depois selecione só a linha do `CREATE DATABASE` e aperte **F5** de novo.
6. Clique com o botão direito em **Databases** e escolha **Refresh**. O banco `consulta_vinculo` deve aparecer.

Os dois comandos precisam ir separados porque o PostgreSQL não aceita `CREATE DATABASE` junto com outro comando na mesma execução.

### Pelo psql

No Windows (o `psql` fica em `C:\Program Files\PostgreSQL\<versão>\bin` se não estiver no PATH):

```powershell
psql -U postgres -f sql\01_criar_banco.sql
```

No Linux:

```sh
sudo -u postgres psql < sql/01_criar_banco.sql
```

A saída esperada é:

```
CREATE ROLE
CREATE DATABASE
```

Se aparecer `already exists`, o usuário ou o banco já foi criado antes. Pode seguir.

## Passo 2: configurar o `.env`

O `.env` guarda os dados de conexão que a API usa. Crie a partir do modelo:

```powershell
Copy-Item .env.example .env
```

```sh
cp .env.example .env
```

Abra o `.env` e preencha:

```dotenv
DB_USER=usuario_local
DB_PASSWORD=senha_local
DB_HOST=localhost
DB_PORT=5432
DB_NAME=consulta_vinculo
```

O `.env` não vai para o Git. Não coloque senha no `.env.example`.

## Passo 3: instalar as dependências e testar a conexão

Se for usar Docker, pule para [Rodar com Docker](#rodar-com-docker).

Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe database.py
```

Linux (se o `venv` reclamar, instale o pacote `python3-venv`):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python database.py
```

O `database.py` só testa a conexão. Se estiver tudo certo, aparece:

```
Conexão realizada com sucesso!
Banco conectado: consulta_vinculo
```

## Passo 4: criar as tabelas

As tabelas não estão em SQL. Elas são criadas pelo `models.py` a partir das classes Python:

```powershell
.\.venv\Scripts\python.exe models.py
```

```sh
.venv/bin/python models.py
```

Saída esperada:

```
Tabelas verificadas com sucesso!
 - trabalhadores
 - empresas
 - vinculos
```

Pode rodar de novo sem problema: ele só cria as tabelas que ainda não existem. Mas ele não altera tabela que já existe. Se uma coluna mudar no `models.py`, apague a tabela e rode de novo.

## Passo 5: cadastrar os dados de exemplo

As tabelas começam vazias. O arquivo [sql/02_dados_exemplo.sql](sql/02_dados_exemplo.sql) cadastra uma pessoa, uma empresa e um vínculo, todos fictícios:

| O quê | Dados |
| --- | --- |
| Pessoa | CPF `00000000000`, Pessoa de Teste, nascida em 01/01/1990 |
| Empresa | CNPJ `00000000000000`, Empresa de Teste |
| Vínculo | Matrícula `TESTE-001`, admitida em 10/01/2025, R$ 3.500,00, ativo e elegível |

Pode rodar quantas vezes quiser. Se os registros já existirem, ele não duplica.

### Pelo pgAdmin

1. Clique com o botão direito no banco **consulta_vinculo** e escolha **Query Tool**.
2. Abra ou cole o `sql/02_dados_exemplo.sql`.
3. Aperte **F5** sem selecionar nada, para rodar o arquivo inteiro.

Atenção para abrir a Query Tool no banco `consulta_vinculo`, e não no `postgres`. Senão aparece `relation "trabalhadores" does not exist`.

### Pelo psql

Windows:

```powershell
psql -h localhost -U usuario_local -d consulta_vinculo -f sql\02_dados_exemplo.sql
```

Linux:

```sh
psql -h localhost -U usuario_local -d consulta_vinculo -f sql/02_dados_exemplo.sql
```

Ele pede a senha do `usuario_local`. Na primeira vez a saída é `INSERT 0 1` três vezes. Nas próximas é `INSERT 0 0`, porque não tinha nada novo para inserir.

### Conferir no banco

O arquivo [sql/03_conferir.sql](sql/03_conferir.sql) mostra os vínculos da pessoa de teste. Rode do mesmo jeito que o anterior. O resultado deve ser:

```
     cpf     |      nome       | matricula |   razao_social   | remuneracao | ativo | elegivel
-------------+-----------------+-----------+------------------+-------------+-------+----------
 00000000000 | Pessoa de Teste | TESTE-001 | Empresa de Teste |     3500.00 | t     | t
```

Vem uma linha por vínculo. Se a pessoa existir sem vínculo, vem uma linha com as colunas do vínculo vazias. Se o CPF não existir, não vem nada.

## Passo 6: subir a API

Windows:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Linux:

```sh
.venv/bin/python -m uvicorn main:app --reload
```

A API fica em http://127.0.0.1:8000. Para parar, aperte `Ctrl+C`.

## Passo 7: fazer uma consulta

Com a API rodando, abra outro terminal:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/consulta/00000000000'
```

```sh
curl http://127.0.0.1:8000/consulta/00000000000
```

Ou abra no navegador: http://127.0.0.1:8000/consulta/000.000.000-00. O CPF pode ir com ou sem pontuação.

Também dá para testar pela tela do Swagger em http://127.0.0.1:8000/docs.

A resposta para a pessoa de teste (resumida, os campos que o exemplo não preenche vêm como `null`):

```json
{
  "cpf": "00000000000",
  "nome": "Pessoa de Teste",
  "dataNascimento": "1990-01-01",
  "elegivel": true,
  "quantidadeVinculos": 1,
  "vinculos": [
    {
      "matricula": "TESTE-001",
      "numeroInscricaoEmpregador": "00000000000000",
      "nomeEmpregador": "Empresa de Teste",
      "dataAdmissao": "2025-01-10",
      "vinculoAtivo": true,
      "remuneracao": 3500.0,
      "elegivel": true
    }
  ],
  "ambiente": "SIMULACAO"
}
```

Como funciona a resposta:

- `elegivel` da pessoa é `true` se pelo menos um vínculo for elegível.
- Os vínculos vêm ordenados pela data de admissão, do mais antigo para o mais novo.
- Pessoa cadastrada sem vínculo volta com `quantidadeVinculos: 0` e lista vazia.

### Erros da consulta

Antes de buscar, a API tira pontos, hífens e espaços do começo e do fim do CPF. Depois exige exatamente 11 números. Ela não valida os dígitos verificadores.

| HTTP | Mensagem | Quando acontece |
| --- | --- | --- |
| 400 | `CPF deve conter 11 digitos` | O CPF não tem 11 números depois da limpeza |
| 404 | `Trabalhador nao encontrado` | O CPF não está na tabela `trabalhadores` |

## Rodar com Docker

O Docker roda só a API. O PostgreSQL continua sendo o da sua máquina, então faça antes os passos 1 e 2.

```sh
docker compose build
docker compose run --rm api python database.py
docker compose run --rm api python models.py
docker compose up -d
```

Os dois `run` fazem o mesmo que os passos 3 e 4. Depois faça o passo 5 (dados de exemplo) e teste como no passo 7. Para parar: `docker compose down`.

Dentro do contêiner, `localhost` é o próprio contêiner, não a sua máquina. Por isso o Compose troca o `DB_HOST` por `host.docker.internal`, que aponta para a sua máquina tanto no Windows quanto no Linux. Se o banco estiver em outro servidor, coloque `DOCKER_DB_HOST=endereço` no `.env`.

### PostgreSQL no Linux com Docker

No Linux, o PostgreSQL vem configurado para aceitar conexão só do próprio computador, e o contêiner chega por outra rede. Para liberar:

1. Em `/etc/postgresql/<versão>/main/postgresql.conf`, deixe a linha assim:
   ```
   listen_addresses = '*'
   ```
2. No final de `/etc/postgresql/<versão>/main/pg_hba.conf`, adicione a rede do Docker:
   ```
   host    consulta_vinculo    usuario_local    172.16.0.0/12    scram-sha-256
   ```
3. Reinicie o PostgreSQL:
   ```sh
   sudo systemctl restart postgresql
   ```

## As tabelas

| Tabela | Guarda | Chaves |
| --- | --- | --- |
| `trabalhadores` | A pessoa | `id`; `cpf` não se repete |
| `empresas` | O empregador | `id`; `cnpj` não se repete |
| `vinculos` | Cada emprego de uma pessoa em uma empresa | `id`; `trabalhador_id` aponta para `trabalhadores` e `empresa_id` para `empresas` |

Uma pessoa pode ter vários vínculos, inclusive na mesma empresa.

CPF e CNPJ são gravados como texto, só os números, sem pontuação. Se fossem número, os zeros do começo se perderiam.

## Cadastrar seus próprios dados

O jeito mais fácil é copiar o `sql/02_dados_exemplo.sql`, trocar os valores e rodar a cópia. A ordem importa: primeiro a pessoa e a empresa, depois o vínculo, que busca os dois pelo CPF e CNPJ.

Colunas de `trabalhadores`:

| Coluna | Tipo | Exemplo |
| --- | --- | --- |
| `cpf` | texto, 11 números, obrigatório | `'12345678901'` |
| `nome` | texto | `'Maria Souza'` |
| `data_nascimento` | data | `'1985-07-20'` |

Colunas de `empresas`:

| Coluna | Tipo | Exemplo |
| --- | --- | --- |
| `cnpj` | texto, 14 números, obrigatório | `'12345678000199'` |
| `razao_social` | texto | `'Comércio Exemplo Ltda'` |
| `nome_fantasia` | texto | `'Loja Exemplo'` |
| `cnae` | texto, 7 números | `'4711302'` |
| `situacao_cadastral` | texto | `'ATIVA'` |
| `data_abertura` | data | `'2010-03-15'` |
| `uf` | texto, 2 letras | `'PR'` |
| `municipio` | texto | `'Curitiba'` |

Colunas de `vinculos`:

| Coluna | Tipo | Exemplo |
| --- | --- | --- |
| `trabalhador_id` | número, obrigatório | buscado pelo CPF, como no arquivo de exemplo |
| `empresa_id` | número, obrigatório | buscado pelo CNPJ, como no arquivo de exemplo |
| `origem_dados` | texto, obrigatório | `'SIMULACAO'` |
| `matricula` | texto | `'MAT-0042'` |
| `data_admissao` | data | `'2023-02-01'` |
| `data_demissao` | data, vazio se ainda trabalha | `NULL` |
| `ativo` | verdadeiro/falso | `TRUE` |
| `categoria_trabalhador` | número | `101` |
| `remuneracao` | valor com 2 casas | `4200.00` |
| `elegivel` | verdadeiro/falso | `TRUE` |
| `motivo_inelegibilidade` | texto, quando não é elegível | `'Vínculo inativo'` |
| `margem_total` | valor | `1470.00` |
| `margem_utilizada` | valor | `300.00` |
| `margem_disponivel` | valor | `1170.00` |
| `quantidade_emprestimos` | número | `1` |
| `saldo_fgts` | valor | `8250.75` |
| `data_referencia` | data dos dados | `'2026-12-01'` |

Datas vão no formato `'AAAA-MM-DD'`, entre aspas simples. Valores usam ponto, não vírgula: `4200.00`.

## Problemas comuns

| Erro | O que fazer |
| --- | --- |
| `KeyError: 'DB_USER'` | Falta o `.env` ou ele está incompleto. Volte ao passo 2. |
| `password authentication failed for user "usuario_local"` | A senha no `.env` é diferente da que foi usada no passo 1. |
| `Connection refused` | O PostgreSQL não está rodando, ou `DB_HOST`/`DB_PORT` estão errados. |
| `relation "trabalhadores" does not exist` | As tabelas não foram criadas (passo 4) ou o SQL foi rodado no banco errado. Confira se está no `consulta_vinculo`. |
| `role "usuario_local" already exists` | O usuário já existe. Pule esse comando. |
| `database "consulta_vinculo" already exists` | O banco já existe. Pule esse comando. |
| `CREATE DATABASE cannot run inside a transaction block` | No pgAdmin, rode o `CREATE DATABASE` sozinho, selecionando só a linha dele. |
| `Peer authentication failed` (Linux, psql) | Faltou o `-h localhost` no comando do `psql`. |
| Consulta volta 404 | O CPF não está cadastrado. Rode o passo 5 ou confira com o `03_conferir.sql`. |
