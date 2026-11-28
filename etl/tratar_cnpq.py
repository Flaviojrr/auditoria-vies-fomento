# Tratamento dos dados do CNPq:
#  1) Painel de Fomento (bolsas e auxílios pagos)
#  2) Painel de Demanda e Atendimento das bolsas PQ (propostas enviadas x aprovadas)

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
        tabela = funcoes.ler_arquivo(caminho, config.COLUNAS_FOMENTO)
        info = {"fonte": "CNPq fomento", "arquivo": os.path.basename(caminho), "linhas_lidas": len(tabela)}

        # 1. Tirar linhas repetidas
        antes = len(tabela)
        tabela = tabela.drop_duplicates()
        info["duplicadas"] = antes - len(tabela)

        # 2. Ano: texto -> número e filtro do período
        tabela["ano"] = tabela["ano"].apply(funcoes.limpar_ano)
        antes = len(tabela)
        tabela = tabela[(tabela["ano"] >= config.ANO_INICIO) & (tabela["ano"] <= config.ANO_FIM)]
        info["fora_do_periodo"] = antes - len(tabela)

        # 3. Valor pago: "R$ 1.234,56" -> 1234.56
        #    Valor vazio ou negativo (estorno) é removido
        tabela["valor_pago"] = tabela["valor_pago"].apply(funcoes.limpar_dinheiro)
        antes = len(tabela)
        tabela = tabela[tabela["valor_pago"].notna() & (tabela["valor_pago"] >= 0)]
        info["invalidas"] = antes - len(tabela)

        # 4. Quantidade de beneficiários: "254,50" -> 254.5
        #    (o CNPq usa número quebrado: quem tem 2 processos no ano conta 0,5 em cada)
        if "qtd_beneficiarios" in tabela.columns:
            tabela["qtd_beneficiarios"] = tabela["qtd_beneficiarios"].apply(funcoes.limpar_dinheiro).fillna(1)
        else:
            tabela["qtd_beneficiarios"] = 1

        # 5. Padronizar sexo, raça e criar o perfil (ex: "Mulher negra")
        tabela = padronizar_pessoa(tabela)

        # 6. Padronizar local, área e modalidade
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
    # 7. Agrupar: o banco guarda a soma por grupo, e não cada linha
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
        tabela = funcoes.ler_arquivo(caminho, config.COLUNAS_DEMANDA)
        info = {"fonte": "CNPq demanda PQ", "arquivo": os.path.basename(caminho), "linhas_lidas": len(tabela),
                "duplicadas": 0}

        tabela["ano"] = tabela["ano"].apply(funcoes.limpar_ano)
        antes = len(tabela)
        tabela = tabela[(tabela["ano"] >= config.ANO_INICIO) & (tabela["ano"] <= config.ANO_FIM)]
        info["fora_do_periodo"] = antes - len(tabela)

        if "parecer" in tabela.columns:
            # Arquivo com uma linha por proposta: FV = favorável (aprovada), DF = desfavorável
            tabela["qtd_submetidas"] = 1
            tabela["qtd_aprovadas"] = 0
            aprovada = tabela["parecer"].str.strip().str.upper().isin(["FV", "FAVORÁVEL", "FAVORAVEL", "APROVADA"])
            tabela.loc[aprovada, "qtd_aprovadas"] = 1
        else:
            # Arquivo já somado, com colunas de submetidas e aprovadas
            tabela["qtd_submetidas"] = pd.to_numeric(tabela["qtd_submetidas"], errors="coerce")
            tabela["qtd_aprovadas"] = pd.to_numeric(tabela["qtd_aprovadas"], errors="coerce")

        # Regra de consistência: não pode ter mais aprovadas do que submetidas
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
    # Sexo e raça faltando NÃO são preenchidos com chute:
    # viram "Não informado" / "Não declarada"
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
