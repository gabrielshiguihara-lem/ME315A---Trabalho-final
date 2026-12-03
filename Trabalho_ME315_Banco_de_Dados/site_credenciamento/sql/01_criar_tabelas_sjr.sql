-- =====================================================================
-- 01_criar_tabelas_sjr.sql
-- Cria as tabelas com os dados do SCImago Journal Rank (SJR).
-- O "IF NOT EXISTS" só cria a tabela se ela ainda não existir.
-- =====================================================================

-- Anos do SJR que já estão no banco
CREATE TABLE IF NOT EXISTS ano_importado (
    ano INTEGER PRIMARY KEY
);

-- Uma linha por revista e por ano
CREATE TABLE IF NOT EXISTS revista_ano (
    sourceid INTEGER NOT NULL,
    ano      INTEGER NOT NULL,
    titulo   TEXT    NOT NULL,
    tipo     TEXT,
    sjr      REAL,
    quartil  TEXT,
    h_index  INTEGER,
    pais     TEXT,
    editora  TEXT,
    PRIMARY KEY (sourceid, ano)
);

-- Cada ISSN da revista em cada ano (o CSV pode ter 2 ISSNs na mesma célula)
CREATE TABLE IF NOT EXISTS issn_ano (
    sourceid INTEGER NOT NULL,
    ano      INTEGER NOT NULL,
    issn     TEXT    NOT NULL
);

-- Cada categoria da revista em cada ano, com o quartil e o SJR
CREATE TABLE IF NOT EXISTS revista_categoria (
    sourceid  INTEGER NOT NULL,
    ano       INTEGER NOT NULL,
    categoria TEXT    NOT NULL,
    quartil   TEXT    NOT NULL,
    sjr       REAL    NOT NULL
);

-- Cada grande área da revista em cada ano
CREATE TABLE IF NOT EXISTS revista_area (
    sourceid INTEGER NOT NULL,
    ano      INTEGER NOT NULL,
    area     TEXT    NOT NULL
);

-- Uma linha por revista (tabela resumo)
CREATE TABLE IF NOT EXISTS revista (
    sourceid INTEGER PRIMARY KEY,
    titulo   TEXT NOT NULL,
    tipo     TEXT,
    pais     TEXT
);

-- Cada par (ISSN, revista) uma vez só (tabela resumo)
CREATE TABLE IF NOT EXISTS revista_issn (
    issn     TEXT    NOT NULL,
    sourceid INTEGER NOT NULL
);
