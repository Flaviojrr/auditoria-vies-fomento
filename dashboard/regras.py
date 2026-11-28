# Regras de negócio (cálculo dos indicadores)

MINIMO_CASOS = 5   # grupos menores que isso não têm a taxa mostrada (RN07)
REFERENCIA = "Homem branco"


def indicadores_fomento(tabela, agrupar_por):
    # RN04 e RN05: soma o valor e os beneficiários e calcula o valor médio
    resultado = tabela.groupby(agrupar_por, as_index=False)[["valor_pago", "qtd_beneficiarios"]].sum()
    resultado["valor_medio"] = resultado["valor_pago"] / resultado["qtd_beneficiarios"]
    # Esconde o valor médio quando o grupo é muito pequeno
    resultado.loc[resultado["qtd_beneficiarios"] < MINIMO_CASOS, "valor_medio"] = None
    return resultado


def indicadores_demanda(tabela, agrupar_por):
    # RN06: taxa de aprovação = aprovadas / submetidas
    resultado = tabela.groupby(agrupar_por, as_index=False)[["qtd_submetidas", "qtd_aprovadas"]].sum()
    resultado["taxa_aprovacao"] = resultado["qtd_aprovadas"] / resultado["qtd_submetidas"]
    resultado.loc[resultado["qtd_submetidas"] < MINIMO_CASOS, "taxa_aprovacao"] = None

    # RN03: regra dos 4/5 -> compara cada grupo com o homem branco
    if "perfil" in agrupar_por:
        outras_colunas = [c for c in agrupar_por if c != "perfil"]
        referencia = resultado[resultado["perfil"] == REFERENCIA]
        referencia = referencia[outras_colunas + ["taxa_aprovacao"]]
        referencia = referencia.rename(columns={"taxa_aprovacao": "taxa_referencia"})
        if len(outras_colunas) > 0:
            resultado = resultado.merge(referencia, on=outras_colunas, how="left")
        else:
            resultado["taxa_referencia"] = referencia["taxa_referencia"].iloc[0] if len(referencia) > 0 else None
        resultado["razao_4_5"] = resultado["taxa_aprovacao"] / resultado["taxa_referencia"]
    return resultado


def indicadores_formacao(tabela, agrupar_por):
    # RN08, RN09 e RN10 (CAPES)
    colunas = ["qtd_discentes", "qtd_titulados", "qtd_evadidos", "soma_meses", "qtd_com_meses"]
    resultado = tabela.groupby(agrupar_por, as_index=False)[colunas].sum()
    encerrados = resultado["qtd_titulados"] + resultado["qtd_evadidos"]
    resultado["taxa_titulacao"] = resultado["qtd_titulados"] / encerrados
    resultado["taxa_evasao"] = resultado["qtd_evadidos"] / encerrados
    resultado["tempo_medio_meses"] = resultado["soma_meses"] / resultado["qtd_com_meses"]
    poucos = encerrados < MINIMO_CASOS
    resultado.loc[poucos, ["taxa_titulacao", "taxa_evasao", "tempo_medio_meses"]] = None
    return resultado
