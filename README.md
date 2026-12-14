# Consulta de vínculos CLT

API em FastAPI para simular consultas de vínculos trabalhistas por CPF. A resposta reúne os dados do trabalhador e, para cada vínculo, informações do empregador, remuneração, margens, elegibilidade e saldo do FGTS.

**Use apenas dados fictícios.** A API consulta o PostgreSQL configurado por você e não exige autenticação. Mantenha o serviço em ambiente local.

## Configurar o banco

Tanto a execução local quanto a via Docker usam um PostgreSQL externo. Se já tiver um banco de simulação e um usuário com permissão para criar tabelas, avance para a configuração do `.env`.

### Criar o banco com SQL

No pgAdmin, abra a ferramenta de consulta no banco `postgres` com uma conta administrativa. Execute cada comando separadamente, com confirmação automática ativada. Substitua a senha de exemplo antes de executar.

```sql
CREATE ROLE usuario_local LOGIN PASSWORD 'senha_local';
```

```sql
CREATE DATABASE consulta_vinculo OWNER usuario_local;
```

O primeiro comando cria a conta usada pela API. O segundo cria o banco e define essa conta como proprietária. Para os próximos exemplos SQL, abra uma nova conexão como `usuario_local` no banco `consulta_vinculo`.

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

As tabelas começam vazias e `importador.py` ainda não tem implementação. Para testar uma consulta bem-sucedida, execute este SQL uma vez no banco de simulação.

```sql
INSERT INTO trabalhadores (cpf, nome, data_nascimento)
VALUES ('00000000000', 'Pessoa de Teste', '1990-01-01')
ON CONFLICT (cpf) DO NOTHING;
```

Consulte [GET /consulta/000.000.000-00](http://127.0.0.1:8000/consulta/000.000.000-00) ou execute em outro terminal, no PowerShell ou no Linux.

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/consulta/00000000000'
```

```sh
curl http://127.0.0.1:8000/consulta/00000000000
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

### Cadastrar uma empresa e um vínculo

Depois de inserir a pessoa do exemplo anterior, execute o bloco abaixo no mesmo banco. O `INSERT ... SELECT` busca os IDs pelo CPF e pelo CNPJ. Se a pessoa não existir, nenhum vínculo será criado.

```sql
INSERT INTO empresas (cnpj, razao_social)
VALUES ('00000000000000', 'Empresa de Teste')
ON CONFLICT (cnpj) DO NOTHING;

INSERT INTO vinculos (
    trabalhador_id, empresa_id, matricula, data_admissao,
    remuneracao, ativo, elegivel, origem_dados
)
SELECT t.id, e.id, 'TESTE-001', '2025-01-10',
       3500.00, TRUE, TRUE, 'SIMULACAO'
FROM trabalhadores AS t
CROSS JOIN empresas AS e
WHERE t.cpf = '00000000000'
  AND e.cnpj = '00000000000000'
  AND NOT EXISTS (
      SELECT 1 FROM vinculos AS v
      WHERE v.trabalhador_id = t.id AND v.empresa_id = e.id
        AND v.matricula = 'TESTE-001'
  );
```

O `ON CONFLICT` preserva os cadastros já existentes. O `NOT EXISTS` evita repetir a matrícula para o mesmo par de trabalhador e empresa ao executar o exemplo novamente.

### Conferir o resultado com SQL

```sql
SELECT t.cpf, t.nome, v.matricula, e.razao_social,
       v.remuneracao, v.ativo, v.elegivel
FROM trabalhadores AS t
LEFT JOIN vinculos AS v ON v.trabalhador_id = t.id
LEFT JOIN empresas AS e ON e.id = v.empresa_id
WHERE t.cpf = '00000000000';
```

A consulta retorna uma linha por vínculo. O `LEFT JOIN` mantém a pessoa no resultado mesmo quando ela não tem vínculo, com `NULL` nas colunas do vínculo e da empresa. Se o CPF não estiver cadastrado, a consulta retorna zero linhas.

Em um banco inicialmente vazio, repita a consulta à API após os dois cadastros. O resultado agora deve incluir `quantidadeVinculos: 1`, `elegivel: true` e a matrícula `TESTE-001` em `vinculos`.

### Validação e erros

A rota `GET /consulta/{cpf}` remove pontos, hífens e espaços nas extremidades. Em seguida, exige 11 dígitos de 0 a 9. Os dígitos verificadores não são validados.

| HTTP | Mensagem em `detail` | Causa |
| --- | --- | --- |
| 400 | `CPF deve conter 11 digitos` | Formato inválido após a limpeza |
| 404 | `Trabalhador nao encontrado` | CPF ausente na tabela de trabalhadores |
