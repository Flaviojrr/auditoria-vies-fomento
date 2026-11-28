-- Criação das tabelas do banco (modelo estrela)
-- Dimensões: perfil, localidade, área, modalidade, nível
-- Fatos: fomento (CNPq), demanda PQ (CNPq) e formação (CAPES)

CREATE SCHEMA IF NOT EXISTS fomento;

DROP TABLE IF EXISTS fomento.fato_fomento CASCADE;
DROP TABLE IF EXISTS fomento.fato_demanda_pq CASCADE;
DROP TABLE IF EXISTS fomento.fato_formacao CASCADE;
DROP TABLE IF EXISTS fomento.dim_perfil CASCADE;
DROP TABLE IF EXISTS fomento.dim_localidade CASCADE;
DROP TABLE IF EXISTS fomento.dim_area CASCADE;
DROP TABLE IF EXISTS fomento.dim_modalidade CASCADE;
DROP TABLE IF EXISTS fomento.dim_nivel CASCADE;

-- ---------- DIMENSÕES ----------

CREATE TABLE fomento.dim_perfil (
    id_perfil    SERIAL PRIMARY KEY,
    sexo         VARCHAR(15),
    cor_raca     VARCHAR(15),
    grupo_racial VARCHAR(15),   -- Negra = Preta + Parda
    perfil       VARCHAR(40)    -- ex: "Mulher negra"
);

CREATE TABLE fomento.dim_localidade (
    id_localidade SERIAL PRIMARY KEY,
    uf            CHAR(2),
    regiao        VARCHAR(15)
);

CREATE TABLE fomento.dim_area (
    id_area     SERIAL PRIMARY KEY,
    grande_area VARCHAR(100),
    area        VARCHAR(150)
);

CREATE TABLE fomento.dim_modalidade (
    id_modalidade SERIAL PRIMARY KEY,
    modalidade    VARCHAR(150),
    categoria     VARCHAR(150)
);

CREATE TABLE fomento.dim_nivel (
    id_nivel SERIAL PRIMARY KEY,
    nivel    VARCHAR(50)
);

-- ---------- FATOS ----------

CREATE TABLE fomento.fato_fomento (
    ano               SMALLINT,
    id_perfil         INT REFERENCES fomento.dim_perfil,
    id_localidade     INT REFERENCES fomento.dim_localidade,
    id_area           INT REFERENCES fomento.dim_area,
    id_modalidade     INT REFERENCES fomento.dim_modalidade,
    qtd_beneficiarios NUMERIC(12,2),   -- pode ser quebrado (metodologia do CNPq)
    valor_pago        NUMERIC(16,2)    -- dinheiro: NUMERIC e não FLOAT
);

CREATE TABLE fomento.fato_demanda_pq (
    ano            SMALLINT,
    id_perfil      INT REFERENCES fomento.dim_perfil,
    id_localidade  INT REFERENCES fomento.dim_localidade,
    id_area        INT REFERENCES fomento.dim_area,
    id_nivel       INT REFERENCES fomento.dim_nivel,
    qtd_submetidas INT,
    qtd_aprovadas  INT,
    CHECK (qtd_aprovadas <= qtd_submetidas)
);

CREATE TABLE fomento.fato_formacao (
    ano              SMALLINT,
    id_localidade    INT REFERENCES fomento.dim_localidade,
    id_area          INT REFERENCES fomento.dim_area,
    grau_academico   VARCHAR(30),
    faixa_etaria     VARCHAR(30),
    qtd_discentes    INT,
    qtd_ingressantes INT,
    qtd_titulados    INT,
    qtd_evadidos     INT,
    soma_meses       INT,
    qtd_com_meses    INT
);
