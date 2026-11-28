-- Passa os dados das tabelas temporárias (stg_...) para o modelo estrela.
-- As tabelas stg_ são criadas pelo Python com o pandas (to_sql).

-- ---------- DIMENSÕES ----------

INSERT INTO fomento.dim_perfil (sexo, cor_raca, grupo_racial, perfil)
SELECT DISTINCT sexo, cor_raca, grupo_racial, perfil FROM fomento.stg_fomento
UNION
SELECT DISTINCT sexo, cor_raca, grupo_racial, perfil FROM fomento.stg_demanda;

INSERT INTO fomento.dim_localidade (uf, regiao)
SELECT DISTINCT uf, regiao FROM fomento.stg_fomento
UNION
SELECT DISTINCT uf, regiao FROM fomento.stg_demanda
UNION
SELECT DISTINCT uf, regiao FROM fomento.stg_formacao;

INSERT INTO fomento.dim_area (grande_area, area)
SELECT DISTINCT grande_area, area FROM fomento.stg_fomento
UNION
SELECT DISTINCT grande_area, area FROM fomento.stg_demanda
UNION
SELECT DISTINCT grande_area, area_avaliacao FROM fomento.stg_formacao;

INSERT INTO fomento.dim_modalidade (modalidade, categoria)
SELECT DISTINCT modalidade, categoria FROM fomento.stg_fomento;

INSERT INTO fomento.dim_nivel (nivel)
SELECT DISTINCT nivel FROM fomento.stg_demanda;

-- ---------- FATOS ----------

INSERT INTO fomento.fato_fomento
SELECT s.ano, p.id_perfil, l.id_localidade, a.id_area, m.id_modalidade, s.qtd_beneficiarios, s.valor_pago
FROM fomento.stg_fomento s
JOIN fomento.dim_perfil p ON p.sexo = s.sexo AND p.cor_raca = s.cor_raca
JOIN fomento.dim_localidade l ON l.uf = s.uf AND l.regiao = s.regiao
JOIN fomento.dim_area a ON a.grande_area = s.grande_area AND a.area = s.area
JOIN fomento.dim_modalidade m ON m.modalidade = s.modalidade AND m.categoria = s.categoria;

INSERT INTO fomento.fato_demanda_pq
SELECT s.ano, p.id_perfil, l.id_localidade, a.id_area, n.id_nivel, s.qtd_submetidas, s.qtd_aprovadas
FROM fomento.stg_demanda s
JOIN fomento.dim_perfil p ON p.sexo = s.sexo AND p.cor_raca = s.cor_raca
JOIN fomento.dim_localidade l ON l.uf = s.uf AND l.regiao = s.regiao
JOIN fomento.dim_area a ON a.grande_area = s.grande_area AND a.area = s.area
JOIN fomento.dim_nivel n ON n.nivel = s.nivel;

INSERT INTO fomento.fato_formacao
SELECT s.ano, l.id_localidade, a.id_area, s.grau_academico, s.faixa_etaria,
       s.qtd_discentes, s.qtd_ingressantes, s.qtd_titulados, s.qtd_evadidos, s.soma_meses, s.qtd_com_meses
FROM fomento.stg_formacao s
JOIN fomento.dim_localidade l ON l.uf = s.uf AND l.regiao = s.regiao
JOIN fomento.dim_area a ON a.grande_area = s.grande_area AND a.area = s.area_avaliacao;

-- Apaga as tabelas temporárias
DROP TABLE fomento.stg_fomento;
DROP TABLE fomento.stg_demanda;
DROP TABLE fomento.stg_formacao;
