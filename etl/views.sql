-- Views com as principais regras de negócio, para consultar direto no banco

-- Taxa de aprovação das bolsas PQ por perfil e ano (RN06)
-- e comparação com o homem branco (regra dos 4/5 - RN03)
CREATE OR REPLACE VIEW fomento.vw_taxa_aprovacao AS
SELECT
    d.ano,
    p.perfil,
    SUM(d.qtd_submetidas) AS submetidas,
    SUM(d.qtd_aprovadas)  AS aprovadas,
    ROUND(SUM(d.qtd_aprovadas) * 1.0 / SUM(d.qtd_submetidas), 3) AS taxa_aprovacao
FROM fomento.fato_demanda_pq d
JOIN fomento.dim_perfil p ON p.id_perfil = d.id_perfil
GROUP BY d.ano, p.perfil;

CREATE OR REPLACE VIEW fomento.vw_regra_4_5 AS
SELECT
    t.ano,
    t.perfil,
    t.taxa_aprovacao,
    r.taxa_aprovacao AS taxa_homem_branco,
    ROUND(t.taxa_aprovacao / r.taxa_aprovacao, 2) AS razao,
    CASE WHEN t.taxa_aprovacao / r.taxa_aprovacao < 0.8 THEN 'INDÍCIO DE VIÉS' ELSE 'ok' END AS resultado
FROM fomento.vw_taxa_aprovacao t
JOIN fomento.vw_taxa_aprovacao r ON r.ano = t.ano AND r.perfil = 'Homem branco'
WHERE t.submetidas >= 5;

-- Valor médio recebido por perfil e ano (RN05)
CREATE OR REPLACE VIEW fomento.vw_valor_medio AS
SELECT
    f.ano,
    p.perfil,
    SUM(f.qtd_beneficiarios) AS beneficiarios,
    SUM(f.valor_pago) AS valor_total,
    ROUND(SUM(f.valor_pago) / SUM(f.qtd_beneficiarios), 2) AS valor_medio
FROM fomento.fato_fomento f
JOIN fomento.dim_perfil p ON p.id_perfil = f.id_perfil
GROUP BY f.ano, p.perfil;
