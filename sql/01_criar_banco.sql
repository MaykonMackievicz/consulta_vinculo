-- Cria a conta usada pela API e o banco de simulação.
-- Execute conectado ao banco "postgres" com uma conta administrativa.
-- Troque a senha de exemplo antes de executar.
--
-- O CREATE DATABASE não roda dentro de uma transação. No pgAdmin, selecione
-- e execute um comando de cada vez. No psql, o arquivo inteiro funciona:
--   Windows: psql -U postgres -f sql\01_criar_banco.sql
--   Linux:   sudo -u postgres psql < sql/01_criar_banco.sql

CREATE ROLE usuario_local LOGIN PASSWORD 'senha_local';

CREATE DATABASE consulta_vinculo OWNER usuario_local;
