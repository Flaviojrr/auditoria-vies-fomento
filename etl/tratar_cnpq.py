import os
import pandas as pd

import config
import funcoes


def tratar_fomento():
    arquivos = funcoes.listar_arquivos(config.PASTA_CNPQ_FOMENTO)
    tabelas = []
    relatorio = []

    for caminho in arquivos:
        print("Lendo", caminho)
        tabela = funcoes.ler_arquivo(caminho)
        info = {"fonte": "CNPq fomento", "arquivo": os.path.basename(caminho), "linhas_lidas": len(tabela)}

        antes = len(tabela)
        tabela = tabela.drop_duplicates()
        info["duplicadas"] = antes - len(tabela)
        tabela = funcoes.renomear_colunas(tabela, config.COLUNAS_FOMENTO)

        tabela["ano"] = tabela["ano"].apply(funcoes.limpar_ano)
        antes = len(tabela)
        tabela = tabela[(tabela["ano"] >= config.ANO_INICIO) & (tabela["ano"] <= config.ANO_FIM)]
        info["fora_do_periodo"] = antes - len(tabela)


        tabela["valor_pago"] = tabela["valor_pago"].apply(funcoes.limpar_dinheiro)
        antes = len(tabela)
        tabela = tabela[tabela["valor_pago"].notna() & (tabela["valor_pago"] >= 0)]
        info["invalidas"] = antes - len(tabela)


        if "qtd_beneficiarios" in tabela.columns:
            tabela["qtd_beneficiarios"] = tabela["qtd_beneficiarios"].apply(funcoes.limpar_dinheiro).fillna(1)
        else:
            tabela["qtd_beneficiarios"] = 1


        tabela = padronizar_pessoa(tabela)


        tabela = padronizar_local_e_area(tabela)
        for coluna in ["modalidade", "categoria"]:
            if coluna not in tabela.columns:
                tabela[coluna] = "NÃO INFORMADO"
            tabela[coluna] = tabela[coluna].apply(funcoes.padronizar_texto)

        info["linhas_finais"] = len(tabela)
        relatorio.append(info)
        tabelas.append(tabela)

    if len(tabelas) == 0:
        return pd.DataFrame(), relatorio

    tudo = pd.concat(tabelas)

    colunas_grupo = ["ano", "sexo", "cor_raca", "grupo_racial", "perfil", "uf", "regiao",
                     "grande_area", "area", "modalidade", "categoria"]
    agrupado = tudo.groupby(colunas_grupo, as_index=False)[["qtd_beneficiarios", "valor_pago"]].sum()
    agrupado["valor_pago"] = agrupado["valor_pago"].round(2)
    agrupado["qtd_beneficiarios"] = agrupado["qtd_beneficiarios"].round(2)
    return agrupado, relatorio


def tratar_demanda():
    arquivos = funcoes.listar_arquivos(config.PASTA_CNPQ_DEMANDA)
    tabelas = []
    relatorio = []

    for caminho in arquivos:
        print("Lendo", caminho)
        tabela = funcoes.renomear_colunas(funcoes.ler_arquivo(caminho), config.COLUNAS_DEMANDA)
        info = {"fonte": "CNPq demanda PQ", "arquivo": os.path.basename(caminho), "linhas_lidas": len(tabela),
                "duplicadas": 0}

        tabela["ano"] = tabela["ano"].apply(funcoes.limpar_ano)
        antes = len(tabela)
        tabela = tabela[(tabela["ano"] >= config.ANO_INICIO) & (tabela["ano"] <= config.ANO_FIM)]
        info["fora_do_periodo"] = antes - len(tabela)

        if "parecer" in tabela.columns:
            tabela["qtd_submetidas"] = 1
            tabela["qtd_aprovadas"] = 0
            aprovada = tabela["parecer"].str.strip().str.upper().isin(["FV", "FAVORÁVEL", "FAVORAVEL", "APROVADA"])
            tabela.loc[aprovada, "qtd_aprovadas"] = 1
        else:
            tabela["qtd_submetidas"] = pd.to_numeric(tabela["qtd_submetidas"], errors="coerce")
            tabela["qtd_aprovadas"] = pd.to_numeric(tabela["qtd_aprovadas"], errors="coerce")


        antes = len(tabela)
        tabela = tabela[tabela["qtd_aprovadas"] <= tabela["qtd_submetidas"]]
        info["invalidas"] = antes - len(tabela)

        tabela = padronizar_pessoa(tabela)
        tabela = padronizar_local_e_area(tabela)
        if "nivel" not in tabela.columns:
            tabela["nivel"] = "NÃO INFORMADO"
        tabela["nivel"] = tabela["nivel"].apply(funcoes.padronizar_texto)

        info["linhas_finais"] = len(tabela)
        relatorio.append(info)
        tabelas.append(tabela)

    if len(tabelas) == 0:
        return pd.DataFrame(), relatorio

    tudo = pd.concat(tabelas)
    colunas_grupo = ["ano", "sexo", "cor_raca", "grupo_racial", "perfil", "uf", "regiao",
                     "grande_area", "area", "nivel"]
    agrupado = tudo.groupby(colunas_grupo, as_index=False)[["qtd_submetidas", "qtd_aprovadas"]].sum()
    return agrupado, relatorio


def padronizar_pessoa(tabela):
    tabela["sexo"] = tabela["sexo"].apply(funcoes.padronizar_sexo)
    tabela["cor_raca"] = tabela["cor_raca"].apply(funcoes.padronizar_raca)
    tabela["grupo_racial"] = tabela["cor_raca"].apply(funcoes.grupo_racial)
    perfis = []
    for sexo, grupo in zip(tabela["sexo"], tabela["grupo_racial"]):
        perfis.append(funcoes.montar_perfil(sexo, grupo))
    tabela["perfil"] = perfis
    return tabela


def padronizar_local_e_area(tabela):
    if "uf" not in tabela.columns:
        tabela["uf"] = "NI"
    tabela["uf"] = tabela["uf"].apply(funcoes.padronizar_uf)
    tabela["regiao"] = tabela["uf"].apply(funcoes.regiao_da_uf)
    for coluna in ["grande_area", "area"]:
        if coluna not in tabela.columns:
            tabela[coluna] = "NÃO INFORMADO"
        tabela[coluna] = tabela[coluna].apply(funcoes.padronizar_texto)
    return tabela
