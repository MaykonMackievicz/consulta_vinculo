-- Cadastra uma pessoa, uma empresa e um vínculo fictícios para testar a API.
-- Execute como usuario_local no banco consulta_vinculo, depois do models.py.
-- Pode ser executado mais de uma vez sem duplicar os cadastros.

INSERT INTO trabalhadores (cpf, nome, data_nascimento)
VALUES ('00000000000', 'Pessoa de Teste', '1990-01-01')
ON CONFLICT (cpf) DO NOTHING;

INSERT INTO empresas (cnpj, razao_social)
VALUES ('00000000000000', 'Empresa de Teste')
ON CONFLICT (cnpj) DO NOTHING;

-- Busca os IDs pelo CPF e pelo CNPJ. O NOT EXISTS evita repetir a matrícula
-- para o mesmo par de trabalhador e empresa.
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
