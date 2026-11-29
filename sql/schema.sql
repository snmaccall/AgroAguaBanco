-- Estrutura relacional do AgroÁgua. Aplicação repetível, sem apagar dados.
CREATE TABLE IF NOT EXISTS municipio (
    codigo_ibge INTEGER PRIMARY KEY,
    nome TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cultura (
    codigo TEXT PRIMARY KEY,
    nome TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS usuario (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username VARCHAR(24) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nome VARCHAR(80) NOT NULL,
    fazenda VARCHAR(80) NOT NULL DEFAULT '',
    municipio_id INTEGER REFERENCES municipio(codigo_ibge),
    comunidade VARCHAR(80) NOT NULL DEFAULT '',
    tratamento TEXT NOT NULL DEFAULT 'produtor(a)',
    papel TEXT NOT NULL DEFAULT 'farmer' CHECK (papel IN ('farmer','admin')),
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS area (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_id BIGINT NOT NULL REFERENCES usuario(id),
    client_key VARCHAR(100) NOT NULL,
    nome VARCHAR(80) NOT NULL CHECK (btrim(nome) <> ''),
    municipio_id INTEGER NOT NULL REFERENCES municipio(codigo_ibge),
    cultura_id TEXT NOT NULL REFERENCES cultura(codigo),
    hectares DOUBLE PRECISION NOT NULL CHECK (hectares > 0 AND hectares <= 1000000),
    vazao_m3h DOUBLE PRECISION NOT NULL CHECK (vazao_m3h > 0 AND vazao_m3h <= 1000000),
    solo TEXT NOT NULL CHECK (solo IN ('arenoso','medio','argiloso')),
    sistema TEXT NOT NULL CHECK (sistema IN ('gotejamento','micro','aspersao','sulco')),
    fase TEXT NOT NULL CHECK (fase IN ('ini','cresc','prod','final')),
    plantio DATE NOT NULL,
    ultima_irrigacao DATE NOT NULL,
    sensores INTEGER NOT NULL DEFAULT 1 CHECK (sensores BETWEEN 0 AND 10000),
    versao INTEGER NOT NULL DEFAULT 1,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (usuario_id, client_key)
);
CREATE INDEX IF NOT EXISTS area_usuario_idx ON area(usuario_id);
