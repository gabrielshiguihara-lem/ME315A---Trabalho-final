-- =====================================================================
-- 03_importar_sjr.sql
-- Passa os dados lidos dos CSVs para as tabelas do SJR.
--
-- Antes deste arquivo, o CSV é lido e gravado em três tabelas auxiliares:
--   sjr_bruto       : as colunas usadas do CSV, mais a coluna ano
--   categoria_bruto : uma linha por categoria  ("Statistics and Probability (Q1)")
--   area_bruto      : uma linha por grande área ("Mathematics")
-- =====================================================================

-- Revista por ano: as colunas passam direto
INSERT INTO revista_ano (sourceid, ano, titulo, tipo, sjr, quartil, h_index, pais, editora)
SELECT sourceid, ano, titulo, tipo, sjr, quartil, h_index, pais, editora
FROM sjr_bruto;

-- ISSNs: a célula tem 1 ISSN (8 caracteres) ou 2 ISSNs separados por
-- ", " (18 caracteres). O primeiro começa no caractere 1, o segundo no 11.
INSERT INTO issn_ano (sourceid, ano, issn)
SELECT sourceid, ano, SUBSTR(issn, 1, 8)
FROM sjr_bruto
WHERE LENGTH(issn) >= 8
UNION
SELECT sourceid, ano, SUBSTR(issn, 11, 8)
FROM sjr_bruto
WHERE LENGTH(issn) = 18;

-- Categorias: "Nome (Q1)" -> nome = tudo menos os 5 últimos caracteres
-- (o TRIM tira espaços que sobram), quartil = os 2 caracteres antes do ")".
-- Só entram as categorias que têm quartil.
INSERT INTO revista_categoria (sourceid, ano, categoria, quartil, sjr)
SELECT c.sourceid,
       c.ano,
       TRIM(SUBSTR(c.texto, 1, LENGTH(c.texto) - 5)),
       SUBSTR(c.texto, LENGTH(c.texto) - 2, 2),
       r.sjr
FROM categoria_bruto AS c
     INNER JOIN revista_ano AS r
        ON  r.sourceid = c.sourceid
        AND r.ano = c.ano
WHERE c.texto LIKE '%(Q_)';

-- Grandes áreas: só tira os textos vazios
INSERT INTO revista_area (sourceid, ano, area)
SELECT sourceid, ano, texto
FROM area_bruto
WHERE texto <> '';

-- Anos que entraram no banco
INSERT INTO ano_importado (ano)
SELECT DISTINCT ano
FROM sjr_bruto;
