-- Lista os vínculos da pessoa de teste, uma linha por vínculo.
-- O LEFT JOIN mantém a pessoa no resultado mesmo sem vínculo, com NULL nas
-- colunas do vínculo e da empresa. CPF não cadastrado retorna zero linhas.

SELECT t.cpf, t.nome, v.matricula, e.razao_social,
       v.remuneracao, v.ativo, v.elegivel
FROM trabalhadores AS t
LEFT JOIN vinculos AS v ON v.trabalhador_id = t.id
LEFT JOIN empresas AS e ON e.id = v.empresa_id
WHERE t.cpf = '00000000000'
ORDER BY v.data_admissao, v.id;
