-- =====================================================================
-- Módulo de Inventário - Construção Civil
-- Schema PostgreSQL (compatível com PostgreSQL 13+)
-- =====================================================================

-- ---------------------------------------------------------------------
-- Tipos enumerados
-- ---------------------------------------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tipo_local') THEN
        CREATE TYPE tipo_local AS ENUM ('DEPOSITO', 'CANTEIRO');
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tipo_movimentacao') THEN
        CREATE TYPE tipo_movimentacao AS ENUM ('ENTRADA', 'SAIDA', 'TRANSFERENCIA', 'AJUSTE');
    END IF;
END$$;

-- ---------------------------------------------------------------------
-- categoria: agrupa insumos (Cimento/agregados, Elétrica, Hidráulica, EPI...)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categoria (
    id           BIGSERIAL PRIMARY KEY,
    nome         VARCHAR(120) NOT NULL UNIQUE,
    descricao    TEXT,
    ativo        BOOLEAN NOT NULL DEFAULT TRUE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------
-- local_estoque: depósito central e canteiros de obra
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS local_estoque (
    id           BIGSERIAL PRIMARY KEY,
    nome         VARCHAR(150) NOT NULL UNIQUE,
    tipo         tipo_local NOT NULL,
    obra_codigo  VARCHAR(60),
    endereco     VARCHAR(255),
    responsavel  VARCHAR(150),
    ativo        BOOLEAN NOT NULL DEFAULT TRUE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------
-- insumo: cadastro mestre dos insumos de construção civil
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS insumo (
    id               BIGSERIAL PRIMARY KEY,
    codigo           VARCHAR(60) NOT NULL UNIQUE,
    descricao        VARCHAR(255) NOT NULL,
    categoria_id     BIGINT REFERENCES categoria(id) ON DELETE SET NULL,
    unidade_medida   VARCHAR(10) NOT NULL,
    preco_referencia NUMERIC(14,2) NOT NULL DEFAULT 0,
    estoque_minimo   NUMERIC(14,3) NOT NULL DEFAULT 0,
    observacao       TEXT,
    ativo            BOOLEAN NOT NULL DEFAULT TRUE,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_insumo_descricao ON insumo (descricao);
CREATE INDEX IF NOT EXISTS idx_insumo_categoria ON insumo (categoria_id);

-- ---------------------------------------------------------------------
-- saldo_estoque: saldo de cada insumo em cada local
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS saldo_estoque (
    id           BIGSERIAL PRIMARY KEY,
    insumo_id    BIGINT NOT NULL REFERENCES insumo(id) ON DELETE CASCADE,
    local_id     BIGINT NOT NULL REFERENCES local_estoque(id) ON DELETE CASCADE,
    quantidade   NUMERIC(14,3) NOT NULL DEFAULT 0,
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_saldo_insumo_local UNIQUE (insumo_id, local_id),
    CONSTRAINT ck_saldo_nao_negativo CHECK (quantidade >= 0)
);
CREATE INDEX IF NOT EXISTS idx_saldo_insumo ON saldo_estoque (insumo_id);
CREATE INDEX IF NOT EXISTS idx_saldo_local  ON saldo_estoque (local_id);

-- ---------------------------------------------------------------------
-- movimentacao: histórico (kardex)
--  ENTRADA       -> local_destino_id
--  SAIDA         -> local_origem_id
--  TRANSFERENCIA -> local_origem_id + local_destino_id
--  AJUSTE        -> local_destino_id (acerto de inventário)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS movimentacao (
    id                BIGSERIAL PRIMARY KEY,
    insumo_id         BIGINT NOT NULL REFERENCES insumo(id) ON DELETE RESTRICT,
    tipo              tipo_movimentacao NOT NULL,
    local_origem_id   BIGINT REFERENCES local_estoque(id) ON DELETE RESTRICT,
    local_destino_id  BIGINT REFERENCES local_estoque(id) ON DELETE RESTRICT,
    quantidade        NUMERIC(14,3) NOT NULL CHECK (quantidade > 0),
    data_movimentacao TIMESTAMPTZ NOT NULL DEFAULT now(),
    documento         VARCHAR(120),
    observacao        TEXT,
    usuario           VARCHAR(120),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_mov_insumo ON movimentacao (insumo_id);
CREATE INDEX IF NOT EXISTS idx_mov_data   ON movimentacao (data_movimentacao);
CREATE INDEX IF NOT EXISTS idx_mov_tipo   ON movimentacao (tipo);

-- ---------------------------------------------------------------------
-- vw_saldo_insumo: saldo consolidado por insumo + flag de mínimo
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_saldo_insumo AS
SELECT
    i.id                AS insumo_id,
    i.codigo,
    i.descricao,
    i.unidade_medida,
    i.estoque_minimo,
    c.nome              AS categoria,
    COALESCE(SUM(s.quantidade), 0)                      AS saldo_total,
    COALESCE(SUM(s.quantidade), 0) * i.preco_referencia AS valor_total,
    CASE WHEN COALESCE(SUM(s.quantidade), 0) < i.estoque_minimo
         THEN TRUE ELSE FALSE END                       AS abaixo_minimo
FROM insumo i
LEFT JOIN categoria c     ON c.id = i.categoria_id
LEFT JOIN saldo_estoque s ON s.insumo_id = i.id
GROUP BY i.id, c.nome;
