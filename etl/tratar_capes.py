import os
import pandas as pd

import config
import funcoes


def tratar_capes():
    arquivos = funcoes.listar_arquivos(config.PASTA_CAPES)
    tabelas = []
    relatorio = []

    for caminho in arquivos:
        print("Lendo", caminho, "(pode demorar)")
        encoding = funcoes.descobrir_encoding(caminho)
        separador = funcoes.descobrir_separador(caminho, encoding)


        pedacos = []
        leitor = pd.read_csv(caminho, sep=separador, encoding=encoding, dtype=str,
                             usecols=list(config.COLUNAS_CAPES.keys()),
                             chunksize=config.TAMANHO_BLOCO)
        for pedaco in leitor:
            pedacos.append(pedaco)
        tabela = pd.concat(pedacos)
        tabela = tabela.rename(columns=config.COLUNAS_CAPES)

        info = {"fonte": "CAPES discentes", "arquivo": os.path.basename(caminho), "linhas_lidas": len(tabela)}


        antes = len(tabela)
        tabela = tabela.drop_duplicates(subset=["id_pessoa", "cd_programa", "grau_academico", "ano"])
        info["duplicadas"] = antes - len(tabela)

        tabela = tabela.drop(columns=["id_pessoa", "cd_programa"])


        tabela["ano"] = tabela["ano"].apply(funcoes.limpar_ano)
        antes = len(tabela)
        tabela = tabela[(tabela["ano"] >= config.ANO_INICIO) & (tabela["ano"] <= config.ANO_FIM)]
        info["fora_do_periodo"] = antes - len(tabela)


        antes = len(tabela)
        tabela = tabela[tabela["situacao"].notna() & tabela["grau_academico"].notna()]
        info["invalidas"] = antes - len(tabela)


        tabela["uf"] = tabela["uf"].apply(funcoes.padronizar_uf)
        tabela["regiao"] = tabela["uf"].apply(funcoes.regiao_da_uf)
        for coluna in ["grande_area", "area_avaliacao", "grau_academico", "faixa_etaria"]:
            tabela[coluna] = tabela[coluna].apply(funcoes.padronizar_texto)


        situacao = tabela["situacao"].str.strip().str.upper()
        tabela["qtd_discentes"] = 1
        tabela["qtd_ingressantes"] = (tabela["ingressante"].str.upper() == "SIM").astype(int)
        tabela["qtd_titulados"] = (situacao == "TITULADO").astype(int)
        tabela["qtd_evadidos"] = situacao.isin(["ABANDONOU", "DESLIGADO"]).astype(int)


        meses = pd.to_numeric(tabela["meses_titulacao"], errors="coerce").tolist()
        matriculas = tabela["dt_matricula"].tolist()
        situacoes = tabela["dt_situacao"].tolist()
        titulados = tabela["qtd_titulados"].tolist()
        meses_corrigidos = []
        for i in range(len(meses)):
            m = meses[i]
            if titulados[i] == 1 and (pd.isna(m) or m == 0):
                inicio = funcoes.converter_data_capes(matriculas[i])
                fim = funcoes.converter_data_capes(situacoes[i])
                m = funcoes.meses_entre(inicio, fim)

            if titulados[i] == 1 and m is not None and not pd.isna(m) and 6 <= m <= 120:
                meses_corrigidos.append(m)
            else:
                meses_corrigidos.append(None)
        tabela["meses_titulacao"] = meses_corrigidos
        tabela["qtd_com_meses"] = tabela["meses_titulacao"].notna().astype(int)
        tabela["soma_meses"] = tabela["meses_titulacao"].fillna(0)

        info["linhas_finais"] = len(tabela)
        relatorio.append(info)


        colunas_grupo = ["ano", "uf", "regiao", "grande_area", "area_avaliacao", "grau_academico", "faixa_etaria"]
        colunas_soma = ["qtd_discentes", "qtd_ingressantes", "qtd_titulados", "qtd_evadidos", "soma_meses", "qtd_com_meses"]
        agrupado = tabela.groupby(colunas_grupo, as_index=False)[colunas_soma].sum()
        tabelas.append(agrupado)

    if len(tabelas) == 0:
        return pd.DataFrame(), relatorio

    resultado = pd.concat(tabelas)
    resultado["soma_meses"] = resultado["soma_meses"].astype(int)
    return resultado, relatorio
