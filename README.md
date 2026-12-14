# Consulta de vínculos CLT

API em FastAPI para simular consultas de vínculos trabalhistas por CPF. A resposta reúne os dados do trabalhador e, para cada vínculo, informações do empregador, remuneração, margens, elegibilidade e saldo do FGTS.

**Use apenas dados fictícios.** A API consulta o PostgreSQL configurado por você e não exige autenticação. Mantenha o serviço em ambiente local.

## Configurar o banco

Crie um banco PostgreSQL vazio e um usuário com permissão para criar tabelas nele. Tanto a execução local quanto a via Docker usam esse banco externo.

Na raiz do projeto, se ainda não tiver um arquivo `.env`, crie-o no PowerShell com `Copy-Item .env.example .env`. Preencha os valores de acordo com sua instalação.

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

### Python no Windows

Com Python 3.13 instalado, execute no PowerShell a partir da raiz do projeto.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe database.py
.\.venv\Scripts\python.exe models.py
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

### Docker Compose

O Compose inicia somente a API. Por padrão, o contêiner acessa o PostgreSQL da máquina pelo endereço `host.docker.internal`. Para usar outro servidor, defina `DOCKER_DB_HOST` no `.env`. Esse valor substitui `DB_HOST` dentro do contêiner.

```sh
docker compose build
docker compose run --rm api python database.py
docker compose run --rm api python models.py
docker compose up -d
```

Para encerrar, execute `docker compose down`.

## Testar uma consulta

Abra o [Swagger UI](http://127.0.0.1:8000/docs) para testar as rotas. A [página inicial](http://127.0.0.1:8000/) retorna o status da API, mas não verifica a conexão com o banco.

As tabelas começam vazias e `importador.py` ainda não tem implementação. Para testar uma consulta bem-sucedida, execute este SQL uma vez no banco de simulação.

```sql
INSERT INTO trabalhadores (cpf, nome, data_nascimento)
VALUES ('00000000000', 'Pessoa de Teste', '1990-01-01');
```

Consulte [GET /consulta/000.000.000-00](http://127.0.0.1:8000/consulta/000.000.000-00) ou execute no PowerShell em outro terminal.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/consulta/00000000000'
```

Como o cadastro de exemplo não tem vínculos, a API retorna HTTP 200 com a lista vazia.

```json
{
  "cpf": "00000000000",
  "nome": "Pessoa de Teste",
  "dataNascimento": "1990-01-01",
  "elegivel": false,
  "quantidadeVinculos": 0,
  "vinculos": [],
  "ambiente": "SIMULACAO"
}
```

O campo `elegivel` do trabalhador será `true` quando pelo menos um vínculo tiver `elegivel = true`.

### Validação e erros

A rota `GET /consulta/{cpf}` remove pontos, hífens e espaços nas extremidades. Em seguida, exige 11 dígitos de 0 a 9. Os dígitos verificadores não são validados.

| HTTP | Mensagem em `detail` | Causa |
| --- | --- | --- |
| 400 | `CPF deve conter 11 digitos` | Formato inválido após a limpeza |
| 404 | `Trabalhador nao encontrado` | CPF ausente na tabela de trabalhadores |
