-- =====================================================================
-- 02_criar_tabelas_docente.sql
-- Cria as tabelas do currículo Lattes enviado e a tabela onde o
-- Python guarda o percentil calculado de cada revista.
-- =====================================================================

-- Percentil da revista em cada categoria e ano (preenchida pelo Python)
CREATE TABLE IF NOT EXISTS percentil (
    sourceid  INTEGER NOT NULL,
    ano       INTEGER NOT NULL,
    categoria TEXT    NOT NULL,
    quartil   TEXT,
    posicao   INTEGER NOT NULL,   -- nº de revistas com SJR <= ao desta
    n         INTEGER NOT NULL,   -- total de revistas na categoria
    percentil REAL    NOT NULL    -- posicao / n
);

CREATE TABLE IF NOT EXISTS docente (
    nome        TEXT,
    id_lattes   TEXT,
    atualizacao TEXT,
    pcd_xml     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS artigo (
    id      INTEGER PRIMARY KEY,
    titulo  TEXT NOT NULL,
    ano     INTEGER,
    revista TEXT,
    issn    TEXT,
    doi     TEXT
);

CREATE TABLE IF NOT EXISTS licenca (
    id         INTEGER PRIMARY KEY,
    tipo       TEXT NOT NULL,      -- parentalidade, medica ou outra
    descricao  TEXT,               -- texto original do Lattes
    inicio     TEXT,               -- AAAA-MM-DD
    fim        TEXT,
    ano_inicio INTEGER,
    ano_fim    INTEGER,
    dias       INTEGER,
    origem     TEXT DEFAULT 'lattes'   -- lattes ou manual
);
