-- =====================================================================
-- 04_atualizar_resumos.sql
-- Refaz as tabelas resumo "revista" e "revista_issn" depois de importar
-- um ou mais anos do SJR.
-- =====================================================================

-- Uma linha por revista (o título pode mudar um pouco entre os anos,
-- o MAX escolhe um só)
DELETE FROM revista;

INSERT INTO revista (sourceid, titulo, tipo, pais)
SELECT sourceid, MAX(titulo), MAX(tipo), MAX(pais)
FROM revista_ano
GROUP BY sourceid;

-- Cada par (ISSN, revista) uma vez só
DELETE FROM revista_issn;

INSERT INTO revista_issn (issn, sourceid)
SELECT DISTINCT issn, sourceid
FROM issn_ano;
