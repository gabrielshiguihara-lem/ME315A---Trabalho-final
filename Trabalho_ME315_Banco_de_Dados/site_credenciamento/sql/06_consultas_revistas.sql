-- =====================================================================
-- 06_consultas_revistas.sql
-- Consultas simples sobre as revistas. Cada consulta começa com uma
-- linha "-- [nome]"; o Python chama a consulta por esse nome.
-- As contas (percentil, médias, rankings) são feitas no Python.
-- =====================================================================

-- [anos_importados]
-- Anos do SJR que estão no banco
SELECT ano
FROM ano_importado
ORDER BY ano;

-- [categorias_do_ano]
-- Revistas de cada categoria em um ano, com o SJR (base do percentil)
SELECT sourceid, ano, categoria, quartil, sjr
FROM revista_categoria
WHERE ano = :ano;

-- [gravar_percentil]
-- Guarda o percentil calculado pelo Python
INSERT INTO percentil (sourceid, ano, categoria, quartil, posicao, n, percentil)
VALUES (:sourceid, :ano, :categoria, :quartil, :posicao, :n, :percentil);

-- [areas]
-- Grandes áreas de um ano
SELECT DISTINCT area
FROM revista_area
WHERE ano = :ano
ORDER BY area;

-- [categorias_da_area]
-- Categorias das revistas de uma área (só as que aparecem em 10 ou mais revistas)
SELECT c.categoria,
       COUNT(*) AS revistas
FROM revista_categoria AS c
     INNER JOIN revista_area AS a ON a.sourceid = c.sourceid
                                 AND a.ano = c.ano
WHERE c.ano = :ano
  AND a.area = :area
GROUP BY c.categoria
HAVING COUNT(*) >= 10
ORDER BY c.categoria;

-- [todas_categorias]
-- Todas as categorias do banco
SELECT DISTINCT categoria
FROM percentil
ORDER BY categoria;

-- [revistas_da_categoria]
-- Revistas de uma categoria em um ano, com o percentil e os dados do SJR
SELECT ra.sourceid,
       ra.titulo,
       p.quartil,
       p.percentil,
       p.posicao,
       p.n,
       ra.sjr,
       ra.h_index,
       ra.pais
FROM percentil AS p
     INNER JOIN revista_ano AS ra ON ra.sourceid = p.sourceid
                                 AND ra.ano = p.ano
WHERE p.ano = :ano
  AND p.categoria = :categoria
  AND ra.titulo LIKE :busca
ORDER BY p.percentil DESC, ra.titulo;

-- [revistas_da_area]
-- Revistas de uma grande área em um ano, uma linha por categoria da revista
SELECT ra.sourceid,
       ra.titulo,
       ra.quartil,
       p.percentil,
       ra.sjr,
       ra.h_index,
       ra.pais
FROM revista_area AS a
     INNER JOIN revista_ano AS ra ON ra.sourceid = a.sourceid
                                 AND ra.ano = a.ano
     INNER JOIN percentil   AS p  ON p.sourceid = ra.sourceid
                                 AND p.ano = ra.ano
WHERE a.ano = :ano
  AND a.area = :area
  AND ra.titulo LIKE :busca;

-- [revistas_do_ano]
-- Todas as revistas de um ano, uma linha por categoria da revista
SELECT ra.sourceid,
       ra.titulo,
       ra.quartil,
       p.percentil,
       ra.sjr,
       ra.h_index,
       ra.pais
FROM revista_ano AS ra
     INNER JOIN percentil AS p ON p.sourceid = ra.sourceid
                              AND p.ano = ra.ano
WHERE ra.ano = :ano
  AND ra.titulo LIKE :busca;

-- [percentis_da_categoria]
-- Percentil de cada revista de uma categoria em cada ano do período
SELECT r.sourceid,
       r.titulo,
       r.pais,
       p.ano,
       p.quartil,
       p.percentil
FROM percentil AS p
     INNER JOIN revista AS r ON r.sourceid = p.sourceid
WHERE p.categoria = :categoria
  AND p.ano BETWEEN :inicio AND :fim;
