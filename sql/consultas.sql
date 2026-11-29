-- Execute após criar um cadastro pelo site.
-- Não selecione hashes de senha para a apresentação.
SELECT a.id, u.username, a.nome, m.nome AS municipio, c.nome AS cultura,
       a.hectares, a.vazao_m3h, a.versao, a.criado_em
FROM area a
JOIN usuario u ON u.id = a.usuario_id
JOIN municipio m ON m.codigo_ibge = a.municipio_id
JOIN cultura c ON c.codigo = a.cultura_id
ORDER BY a.id DESC;

SELECT u.username, COUNT(a.id) AS quantidade_areas,
       COALESCE(SUM(a.hectares), 0) AS hectares
FROM usuario u LEFT JOIN area a ON a.usuario_id = u.id
GROUP BY u.id, u.username ORDER BY u.username;
