import os

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

import regras

st.set_page_config(page_title="Auditoria de Viés no Fomento", layout="wide")


CORES = {
    "Homem branco": "#257de0", "Mulher branca": "#84b9f3",
    "Homem negro": "#f47230", "Mulher negra": "#f7a77d",
    "Homem amarelo": "#00b894", "Mulher amarela": "#7fdcc9",
    "Homem indígena": "#f2a600", "Mulher indígena": "#f8d27f",
    "Homem (raça não declarada)": "#ee7fac", "Mulher (raça não declarada)": "#f6bfd5",
    "Sexo não informado": "#9c9c9c",
}


def pegar_url():
    load_dotenv()
    url = os.getenv("DATABASE_URL_DASHBOARD") or os.getenv("DATABASE_URL")
    if url is None:
        url = st.secrets["DATABASE_URL"]
    return url.replace("postgres://", "postgresql://", 1)


@st.cache_data(ttl=600)
def carregar_dados():
    banco = create_engine(pegar_url())
    fomento = pd.read_sql("""
        SELECT f.ano, p.sexo, p.grupo_racial, p.perfil, l.uf, l.regiao, a.grande_area, a.area,
               m.modalidade, f.qtd_beneficiarios, f.valor_pago
        FROM fomento.fato_fomento f
        JOIN fomento.dim_perfil p ON p.id_perfil = f.id_perfil
        JOIN fomento.dim_localidade l ON l.id_localidade = f.id_localidade
        JOIN fomento.dim_area a ON a.id_area = f.id_area
        JOIN fomento.dim_modalidade m ON m.id_modalidade = f.id_modalidade""", banco)
    demanda = pd.read_sql("""
        SELECT d.ano, p.sexo, p.grupo_racial, p.perfil, l.uf, l.regiao, a.grande_area, a.area,
               n.nivel, d.qtd_submetidas, d.qtd_aprovadas
        FROM fomento.fato_demanda_pq d
        JOIN fomento.dim_perfil p ON p.id_perfil = d.id_perfil
        JOIN fomento.dim_localidade l ON l.id_localidade = d.id_localidade
        JOIN fomento.dim_area a ON a.id_area = d.id_area
        JOIN fomento.dim_nivel n ON n.id_nivel = d.id_nivel""", banco)
    formacao = pd.read_sql("""
        SELECT c.ano, l.uf, l.regiao, a.grande_area, a.area, c.grau_academico, c.faixa_etaria,
               c.qtd_discentes, c.qtd_titulados, c.qtd_evadidos, c.soma_meses, c.qtd_com_meses
        FROM fomento.fato_formacao c
        JOIN fomento.dim_localidade l ON l.id_localidade = c.id_localidade
        JOIN fomento.dim_area a ON a.id_area = c.id_area""", banco)

    fomento["valor_pago"] = fomento["valor_pago"].astype(float)
    fomento["qtd_beneficiarios"] = fomento["qtd_beneficiarios"].astype(float)
    return fomento, demanda, formacao


fomento, demanda, formacao = carregar_dados()

st.title("Auditoria de Viés Étnico-Gênero no Fomento à Pesquisa")
st.caption("Dados abertos do CNPq e da CAPES · ODS 5 (Igualdade de Gênero) e ODS 18 (Igualdade Étnico-Racial)")


st.sidebar.header("Filtros")
anos = sorted(set(fomento["ano"]) | set(demanda["ano"]) | set(formacao["ano"]))
ano_inicio, ano_fim = st.sidebar.select_slider("Período", options=anos, value=(anos[0], anos[-1]))
regioes = st.sidebar.multiselect("Região", sorted(fomento["regiao"].unique()))

if regioes:
    ufs_possiveis = fomento[fomento["regiao"].isin(regioes)]["uf"].unique()
else:
    ufs_possiveis = fomento["uf"].unique()
ufs = st.sidebar.multiselect("Estado (UF)", sorted(ufs_possiveis))
sexos = st.sidebar.multiselect("Sexo", ["Feminino", "Masculino"])
racas = st.sidebar.multiselect("Grupo racial", ["Branca", "Negra", "Amarela", "Indígena", "Não declarada"])
areas = st.sidebar.multiselect("Grande área", sorted(fomento["grande_area"].unique()))
faixas = st.sidebar.multiselect("Faixa etária (só CAPES)", sorted(formacao["faixa_etaria"].unique()),
                                help="Os dados do CNPq não têm idade, por isso este filtro vale só para a aba Formação.")
perfis_grafico = st.sidebar.multiselect(
    "Perfis que aparecem nos gráficos", list(CORES.keys()),
    default=["Homem branco", "Mulher branca", "Homem negro", "Mulher negra"])


def aplicar_filtros(tabela, filtrar_pessoa):
    tabela = tabela[(tabela["ano"] >= ano_inicio) & (tabela["ano"] <= ano_fim)]
    if regioes:
        tabela = tabela[tabela["regiao"].isin(regioes)]
    if ufs:
        tabela = tabela[tabela["uf"].isin(ufs)]
    if areas:
        tabela = tabela[tabela["grande_area"].isin(areas)]
    if filtrar_pessoa and sexos:
        tabela = tabela[tabela["sexo"].isin(sexos)]
    if filtrar_pessoa and racas:
        tabela = tabela[tabela["grupo_racial"].isin(racas)]
    return tabela


fomento_f = aplicar_filtros(fomento, True)
demanda_f = aplicar_filtros(demanda, True)
formacao_f = aplicar_filtros(formacao, False)
if faixas:
    formacao_f = formacao_f[formacao_f["faixa_etaria"].isin(faixas)]

demanda_sem_filtro_pessoa = aplicar_filtros(demanda, False)


def porcentagem(numero):
    if numero is None or pd.isna(numero):
        return "-"
    return f"{numero * 100:.1f}%".replace(".", ",")


total = fomento_f["qtd_beneficiarios"].sum()
mulheres = fomento_f[fomento_f["sexo"] == "Feminino"]["qtd_beneficiarios"].sum()
negros = fomento_f[fomento_f["grupo_racial"] == "Negra"]["qtd_beneficiarios"].sum()
nao_declarada = fomento_f[fomento_f["grupo_racial"] == "Não declarada"]["qtd_beneficiarios"].sum()

taxas = regras.indicadores_demanda(demanda_sem_filtro_pessoa, ["perfil"])
razao_mulher_negra = taxas[taxas["perfil"] == "Mulher negra"]["razao_4_5"]
razao_mulher_negra = razao_mulher_negra.iloc[0] if len(razao_mulher_negra) > 0 else None

col1, col2, col3, col4 = st.columns(4)
col1.metric("Mulheres (bolsas)", porcentagem(mulheres / total if total else None))
col2.metric("Negros (bolsas)", porcentagem(negros / total if total else None))
if len(demanda) == 0:
    medias = regras.indicadores_fomento(fomento_f, ["perfil"]).set_index("perfil")["valor_medio"]
    if "Mulher negra" in medias.index and "Homem branco" in medias.index:
        diferenca = medias["Mulher negra"] / medias["Homem branco"] - 1
        col3.metric("Valor médio: mulher negra vs homem branco", porcentagem(diferenca))
    else:
        col3.metric("Valor médio: mulher negra vs homem branco", "-")
elif razao_mulher_negra is None or pd.isna(razao_mulher_negra):
    col3.metric("Regra 4/5 – mulher negra", "-")
elif razao_mulher_negra < 0.8:
    col3.metric("Regra 4/5 – mulher negra", f"{razao_mulher_negra:.2f} ⚠".replace(".", ","))
else:
    col3.metric("Regra 4/5 – mulher negra", f"{razao_mulher_negra:.2f} ✓".replace(".", ","))
col4.metric("Raça não declarada", porcentagem(nao_declarada / total if total else None))
if len(demanda) == 0:
    st.caption("Valor médio = valor pago ÷ beneficiários. O valor de cada bolsa é tabelado; a diferença mostra "
               "que os grupos estão em modalidades diferentes (ex.: Iniciação Científica x bolsa PQ).")
else:
    st.caption("Regra dos 4/5: taxa de aprovação PQ do grupo ÷ taxa do homem branco. Abaixo de 0,80 = indício de viés.")

aba1, aba2, aba3 = st.tabs(["Fomento (CNPq)", "Auditoria bolsas PQ", "Formação (CAPES)"])


with aba1:
    metricas = {"Valor médio por pessoa (R$)": "valor_medio",
                "Valor total pago (R$)": "valor_pago",
                "Número de beneficiários": "qtd_beneficiarios"}
    escolha = st.selectbox("Métrica", list(metricas.keys()))
    coluna = metricas[escolha]

    dados = regras.indicadores_fomento(fomento_f, ["ano", "perfil"])
    dados = dados[dados["perfil"].isin(perfis_grafico)]
    grafico = px.line(dados, x="ano", y=coluna, color="perfil", markers=True, color_discrete_map=CORES,
                      labels={coluna: escolha, "ano": "Ano", "perfil": "Perfil"})
    st.plotly_chart(grafico, width="stretch")


    st.subheader("Detalhar por área")
    grande_area = st.selectbox("Escolha a grande área", sorted(fomento_f["grande_area"].unique()))
    detalhe = fomento_f[fomento_f["grande_area"] == grande_area]
    detalhe = regras.indicadores_fomento(detalhe, ["area", "perfil"])
    detalhe = detalhe[detalhe["perfil"].isin(perfis_grafico)]
    grafico2 = px.bar(detalhe, x="area", y=coluna, color="perfil", barmode="group", color_discrete_map=CORES,
                      labels={coluna: escolha, "area": "Área", "perfil": "Perfil"})
    st.plotly_chart(grafico2, width="stretch")
    with st.expander("Ver tabela"):
        st.dataframe(detalhe)


with aba2:
    if len(demanda) == 0:
        st.warning("Os dados das chamadas de bolsa PQ (propostas enviadas e aprovadas) ainda não foram carregados, "
                   "porque o Painel de Chamadas PQ do CNPq não oferece download dos dados.")
    else:
        st.write("A bolsa de Produtividade em Pesquisa (PQ) é o topo da carreira. "
                 "Aqui comparo a chance de aprovação de cada perfil com a do **homem branco**.")
        metricas = {"Regra 4/5 (razão)": "razao_4_5", "Taxa de aprovação": "taxa_aprovacao",
                    "Propostas enviadas": "qtd_submetidas"}
        escolha = st.selectbox("Métrica ", list(metricas.keys()))
        coluna = metricas[escolha]
        eixo = st.radio("Ver por", ["Ano", "Região", "Grande área"], horizontal=True)
        colunas_eixo = {"Ano": "ano", "Região": "regiao", "Grande área": "grande_area"}

        dados = regras.indicadores_demanda(demanda_sem_filtro_pessoa, [colunas_eixo[eixo], "perfil"])
        dados = dados[dados["perfil"].isin(perfis_grafico)]
        if eixo == "Ano":
            grafico = px.line(dados, x="ano", y=coluna, color="perfil", markers=True, color_discrete_map=CORES,
                              labels={coluna: escolha, "ano": "Ano", "perfil": "Perfil"})
        else:
            grafico = px.bar(dados, x=colunas_eixo[eixo], y=coluna, color="perfil", barmode="group",
                             color_discrete_map=CORES, labels={coluna: escolha, "perfil": "Perfil"})
        if coluna == "razao_4_5":
            grafico.add_hline(y=0.8, line_dash="dash", line_color="red", annotation_text="limite 0,80")
        st.plotly_chart(grafico, width="stretch")

        st.subheader("Resultado da auditoria no período e filtros escolhidos")
        resumo = regras.indicadores_demanda(demanda_sem_filtro_pessoa, ["perfil"])
        resumo["resultado"] = "ok"
        resumo.loc[resumo["razao_4_5"] < 0.8, "resultado"] = "⚠ indício de viés"
        resumo = resumo.sort_values("razao_4_5")
        st.dataframe(resumo[["perfil", "qtd_submetidas", "qtd_aprovadas", "taxa_aprovacao", "razao_4_5", "resultado"]],
                     hide_index=True)
        st.caption("A regra dos 4/5 mostra onde investigar, mas sozinha não prova discriminação.")

with aba3:
    st.info("A base de discentes da CAPES 2021-2024 não tem sexo nem raça. "
            "Esta aba mostra o contexto da formação na pós-graduação.")
    graus = st.multiselect("Grau acadêmico", sorted(formacao_f["grau_academico"].unique()))
    if graus:
        formacao_f = formacao_f[formacao_f["grau_academico"].isin(graus)]
    metricas = {"Taxa de titulação": "taxa_titulacao", "Taxa de evasão": "taxa_evasao",
                "Tempo médio até o título (meses)": "tempo_medio_meses", "Número de discentes": "qtd_discentes"}
    escolha = st.selectbox("Métrica  ", list(metricas.keys()))
    coluna = metricas[escolha]
    eixo = st.radio("Ver por ", ["Região", "Grande área", "Faixa etária", "Ano"], horizontal=True)
    colunas_eixo = {"Região": "regiao", "Grande área": "grande_area", "Faixa etária": "faixa_etaria", "Ano": "ano"}

    dados = regras.indicadores_formacao(formacao_f, [colunas_eixo[eixo], "grau_academico"])
    grafico = px.bar(dados, x=colunas_eixo[eixo], y=coluna, color="grau_academico", barmode="group",
                     labels={coluna: escolha, "grau_academico": "Grau"})
    st.plotly_chart(grafico, width="stretch")


    st.subheader("Detalhar por estado")
    regiao = st.selectbox("Escolha a região", sorted(formacao_f["regiao"].unique()))
    por_uf = regras.indicadores_formacao(formacao_f[formacao_f["regiao"] == regiao], ["uf"])
    st.plotly_chart(px.bar(por_uf, x="uf", y=coluna, labels={coluna: escolha, "uf": "UF"}), width="stretch")
