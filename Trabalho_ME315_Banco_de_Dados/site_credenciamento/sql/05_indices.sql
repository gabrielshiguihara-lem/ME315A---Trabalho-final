-- =====================================================================
-- 05_indices.sql
-- Índices: não mudam nenhum resultado, só deixam as buscas por
-- categoria, ano e ISSN mais rápidas nas telas do site.
-- =====================================================================
CREATE INDEX IF NOT EXISTS idx_categoria_ano ON revista_categoria (ano);
CREATE INDEX IF NOT EXISTS idx_categoria_revista ON revista_categoria (sourceid, ano);
CREATE INDEX IF NOT EXISTS idx_percentil ON percentil (sourceid, ano);
CREATE INDEX IF NOT EXISTS idx_percentil_cat ON percentil (categoria, ano);
CREATE INDEX IF NOT EXISTS idx_issn ON revista_issn (issn);
CREATE INDEX IF NOT EXISTS idx_area ON revista_area (area, ano);
CREATE INDEX IF NOT EXISTS idx_area_revista ON revista_area (sourceid, ano);
