-- =====================================================================
-- 07_consultas_docente.sql
-- Gravação e consultas dos dados do currículo Lattes enviado.
-- Cada comando começa com uma linha "-- [nome]"; o Python chama pelo nome.
-- =====================================================================

-- [apagar_docente]
DELETE FROM docente;

-- [apagar_artigos]
DELETE FROM artigo;

-- [apagar_licencas]
DELETE FROM licenca;

-- [gravar_docente]
INSERT INTO docente (nome, id_lattes, atualizacao, pcd_xml)
VALUES (:nome, :id_lattes, :atualizacao, :pcd_xml);

-- [gravar_artigo]
INSERT INTO artigo (titulo, ano, revista, issn, doi)
VALUES (:titulo, :ano, :revista, :issn, :doi);

-- [gravar_licenca]
INSERT INTO licenca (tipo, descricao, inicio, fim, ano_inicio, ano_fim, dias, origem)
VALUES (:tipo, :descricao, :inicio, :fim, :ano_inicio, :ano_fim, :dias, :origem);

-- [remover_licenca]
DELETE FROM licenca
WHERE id = :id;

-- [dados_docente]
SELECT nome, id_lattes, atualizacao, pcd_xml
FROM docente;

-- [lista_licencas]
SELECT id, tipo, descricao, inicio, fim, ano_inicio, ano_fim, dias, origem
FROM licenca
ORDER BY inicio;

-- [licencas_no_periodo]
-- Licenças com pelo menos um dia dentro do período base
SELECT tipo, dias
FROM licenca
WHERE ano_inicio <= :fim
  AND ano_fim >= :inicio;

-- [artigos]
SELECT id, titulo, ano, revista, issn
FROM artigo
ORDER BY ano DESC;

-- [percentis_dos_artigos]
-- Cruza artigo -> ISSN -> revista -> percentil, nos anos do período.
-- Uma linha por artigo, categoria e ano. O Python escolhe o maior percentil.
SELECT a.id      AS artigo_id,
       r.titulo  AS revista,
       p.categoria,
       p.ano,
       p.quartil,
       p.posicao,
       p.n,
       p.percentil
FROM artigo AS a
     INNER JOIN revista_issn AS i ON i.issn = a.issn
     INNER JOIN revista      AS r ON r.sourceid = i.sourceid
     INNER JOIN percentil    AS p ON p.sourceid = i.sourceid
WHERE a.ano BETWEEN :inicio AND :fim
  AND p.ano BETWEEN :inicio AND :fim;

-- [categorias_dos_artigos]
-- Categorias das revistas em que o docente publicou (cada artigo uma vez por categoria)
SELECT DISTINCT c.categoria, a.id AS artigo_id
FROM artigo AS a
     INNER JOIN revista_issn      AS i ON i.issn = a.issn
     INNER JOIN revista_categoria AS c ON c.sourceid = i.sourceid;

-- [revistas_do_docente]
SELECT DISTINCT i.sourceid
FROM artigo AS a
     INNER JOIN revista_issn AS i ON i.issn = a.issn;
