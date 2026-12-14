# Consulta de vínculos CLT

API em FastAPI para simular consultas de vínculos trabalhistas por CPF. A resposta reúne os dados do trabalhador e, para cada vínculo, informações do empregador, remuneração, margens, elegibilidade e saldo do FGTS.

**Use apenas dados fictícios.** A API consulta o PostgreSQL configurado por você e não exige autenticação. Mantenha o serviço em ambiente local.

## Configurar o banco

Tanto a execução local quanto a via Docker usam um PostgreSQL externo. Se já tiver um banco de simulação e um usuário com permissão para criar tabelas, avance para a configuração do `.env`.

### Criar o banco com SQL

Os comandos estão em [sql/01_criar_banco.sql](sql/01_criar_banco.sql). Troque a senha de exemplo antes de executar. O arquivo cria a conta usada pela API e o banco, com essa conta como proprietária.

Execute conectado ao banco `postgres` com uma conta administrativa. No pgAdmin, abra a ferramenta de consulta, selecione um comando de cada vez e execute, com confirmação automática ativada, porque o `CREATE DATABASE` não roda junto com outro comando. No `psql`, o arquivo inteiro funciona de uma vez.

```sh
psql -U postgres -f sql/01_criar_banco.sql
```

Para os próximos arquivos SQL, conecte-se como `usuario_local` no banco `consulta_vinculo`.

### Configurar o arquivo de ambiente

Na raiz do projeto, se ainda não tiver um arquivo `.env`, crie-o com `Copy-Item .env.example .env` no PowerShell ou `cp .env.example .env` no Linux. Preencha os valores de acordo com sua instalação.

```dotenv
DB_USER=usuario_local
DB_PASSWORD=senha_local
DB_HOST=localhost
DB_PORT=5432
DB_NAME=consulta_vinculo
```

O Git ignora o `.env`. Mantenha as credenciais fora do `.env.example`.

## Iniciar a API

Escolha uma das duas opções. Em ambas, `database.py` testa a conexão e `models.py` cria as tabelas ausentes (`trabalhadores`, `empresas` e `vinculos`).

### Python

Com Python 3.13 instalado, execute a partir da raiz do projeto. No Windows, use o PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe database.py
.\.venv\Scripts\python.exe models.py
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

No Linux, use o terminal. Se o `venv` não estiver disponível, instale o pacote `python3-venv` da distribuição.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python database.py
.venv/bin/python models.py
.venv/bin/python -m uvicorn main:app --reload
```

### Docker Compose

O Compose inicia somente a API. Por padrão, o contêiner acessa o PostgreSQL da máquina pelo endereço `host.docker.internal`. Para usar outro servidor, defina `DOCKER_DB_HOST` no `.env`. Esse valor substitui `DB_HOST` dentro do contêiner.

No Linux, o `compose.yaml` mapeia `host.docker.internal` para o gateway do Docker. O PostgreSQL da máquina precisa aceitar conexões dessa rede: ajuste `listen_addresses` no `postgresql.conf` e libere a faixa do Docker (geralmente `172.16.0.0/12`) no `pg_hba.conf`.

```sh
docker compose build
docker compose run --rm api python database.py
docker compose run --rm api python models.py
docker compose up -d
```

Para encerrar, execute `docker compose down`.

## Como os dados se relacionam

Ao executar [models.py](models.py), o SQLAlchemy gera os comandos `CREATE TABLE` para as tabelas ausentes. Esse passo não atualiza a estrutura de tabelas existentes nem insere dados.

| Tabela | O que representa | Chaves |
| --- | --- | --- |
| `trabalhadores` | Uma pessoa, com nome e data de nascimento | `id` é a chave primária e `cpf` é único |
| `empresas` | Um empregador, com razão social e localização | `id` é a chave primária e `cnpj` é único |
| `vinculos` | Uma relação de trabalho, com matrícula, datas, remuneração e elegibilidade | `id` identifica o vínculo. As chaves estrangeiras `trabalhador_id` e `empresa_id` apontam para os respectivos cadastros |

Uma pessoa pode ter vários vínculos, inclusive com a mesma empresa. Cada vínculo exige um trabalhador, uma empresa e uma `origem_dados`. Grave CPF e CNPJ como texto sem pontuação para preservar os zeros à esquerda.

## Testar uma consulta

Abra o [Swagger UI](http://127.0.0.1:8000/docs) para testar as rotas. A [página inicial](http://127.0.0.1:8000/) retorna o status da API, mas não verifica a conexão com o banco.

As tabelas começam vazias e `importador.py` ainda não tem implementação. Para testar uma consulta bem-sucedida, depois de criar as tabelas com `models.py`, execute [sql/02_dados_exemplo.sql](sql/02_dados_exemplo.sql) no banco de simulação. Ele cadastra uma pessoa, uma empresa e um vínculo fictícios. Pode ser executado mais de uma vez sem duplicar os cadastros.

```sh
psql -U usuario_local -d consulta_vinculo -f sql/02_dados_exemplo.sql
```

No pgAdmin, abra o arquivo na ferramenta de consulta e execute-o inteiro.

Consulte [GET /consulta/000.000.000-00](http://127.0.0.1:8000/consulta/000.000.000-00) ou execute em outro terminal, no PowerShell ou no Linux.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/consulta/00000000000'
```

```sh
curl http://127.0.0.1:8000/consulta/00000000000
```

A resposta traz a pessoa com um vínculo. Os campos que o exemplo não preenche voltam como `null`.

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
      "elegivel": true,
      "...": "demais campos null"
    }
  ],
  "ambiente": "SIMULACAO"
}
```

O campo `elegivel` do trabalhador é `true` quando pelo menos um vínculo tem `elegivel = true`. Uma pessoa cadastrada sem vínculos retorna HTTP 200 com `quantidadeVinculos: 0` e a lista vazia. Os vínculos vêm ordenados por data de admissão.

### Conferir o resultado com SQL

Para ver os mesmos dados direto no banco, execute [sql/03_conferir.sql](sql/03_conferir.sql). Ele retorna uma linha por vínculo da pessoa de teste. Se ela não tiver vínculo, a linha aparece com `NULL` nas colunas do vínculo e da empresa. Se o CPF não estiver cadastrado, o resultado vem vazio.

### Validação e erros

A rota `GET /consulta/{cpf}` remove pontos, hífens e espaços nas extremidades. Em seguida, exige 11 dígitos de 0 a 9. Os dígitos verificadores não são validados.

| HTTP | Mensagem em `detail` | Causa |
| --- | --- | --- |
| 400 | `CPF deve conter 11 digitos` | Formato inválido após a limpeza |
| 404 | `Trabalhador nao encontrado` | CPF ausente na tabela de trabalhadores |
