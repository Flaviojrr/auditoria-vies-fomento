# Configurações do projeto
# Tudo que pode mudar fica aqui, para não precisar mexer no resto do código.

# Período analisado (recorte temporal para economizar espaço no banco)
ANO_INICIO = 2013
ANO_FIM = 2024

# Quantas linhas o pandas lê por vez (leitura em pedaços / chunks)
TAMANHO_BLOCO = 100000

# O banco gratuito da Aiven tem 1 GB. Se passar disso, a carga é cancelada.
LIMITE_BANCO_MB = 900

# Grupos com menos casos que isso não têm a taxa mostrada no painel
MINIMO_CASOS = 5

# Pastas onde ficam os arquivos baixados
PASTA_CNPQ_FOMENTO = "data/raw/cnpq_fomento"
PASTA_CNPQ_DEMANDA = "data/raw/cnpq_demanda_pq"
PASTA_CAPES = "data/raw/capes_discentes"
PASTA_SAIDA = "data/processed"

# Links dos arquivos da CAPES (Discentes da Pós-Graduação), usados pelo baixar_capes.py
LINKS_CAPES = {
    2021: "https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/fda8010e-d5db-4f00-a159-7940b3197d50/download/br-capes-colsucup-discentes-2021-2025-03-31.csv",
    2022: "https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/a633b62f-bff1-479e-b546-9d961151bf59/download/br-capes-colsucup-discentes-2022-2025-03-31.csv",
    2023: "https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/9834def9-859e-4f6f-b41e-dd84829e585f/download/br-capes-colsucup-discentes-2023-2025-03-31.csv",
    2024: "https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/8afca354-18d5-4b6c-9158-2695fb26ad86/download/br-capes-colsucup-discentes-2024-2025-12-01.csv",
}

# ---------------------------------------------------------------------------
# Nomes das colunas
# À esquerda: nome que aparece no arquivo (em minúsculo).
# À direita: nome que eu uso no código.
# Se o arquivo do CNPq vier com outro nome de coluna, é só adicionar aqui.
# ---------------------------------------------------------------------------

COLUNAS_FOMENTO = {
    # nomes do "Extrator de Dados" do Painel de Fomento do CNPq
    "ano de exercício": "ano",
    "linha de fomento": "categoria",
    "grande area": "grande_area",
    "area": "area",
    "modalidade": "modalidade",
    "unidade federação": "uf",
    "sexo": "sexo",
    "cor ou raça": "cor_raca",
    "benef. modal / ano": "qtd_beneficiarios",
    "valor em real (r$)": "valor_pago",
    # outros nomes possíveis
    "ano": "ano",
    "grande área": "grande_area",
    "área": "area",
    "uf": "uf",
    "cor/raça": "cor_raca",
    "valor pago": "valor_pago",
}

COLUNAS_DEMANDA = {
    "ano": "ano",
    "ano chamada": "ano",
    "cat-nível": "nivel",
    "nível": "nivel",
    "grande área": "grande_area",
    "área": "area",
    "área do conhecimento": "area",
    "uf": "uf",
    "região": "regiao",
    "sexo": "sexo",
    "cor/raça": "cor_raca",
    "cor ou raça": "cor_raca",
    "raça/cor": "cor_raca",
    "parecer": "parecer",
    "situação": "parecer",
    "submetidas": "qtd_submetidas",
    "aprovadas": "qtd_aprovadas",
}

# Na CAPES os nomes são fixos. Só leio estas colunas.
# Nome, CPF, orientador, título da tese e ano de nascimento NÃO são lidos (LGPD).
COLUNAS_CAPES = {
    "AN_BASE": "ano",
    "NM_GRANDE_AREA_CONHECIMENTO": "grande_area",
    "NM_AREA_AVALIACAO": "area_avaliacao",
    "NM_REGIAO": "regiao",
    "SG_UF_PROGRAMA": "uf",
    "CD_PROGRAMA_IES": "cd_programa",
    "ID_PESSOA": "id_pessoa",
    "DS_FAIXA_ETARIA": "faixa_etaria",
    "DS_GRAU_ACADEMICO_DISCENTE": "grau_academico",
    "ST_INGRESSANTE": "ingressante",
    "NM_SITUACAO_DISCENTE": "situacao",
    "DT_MATRICULA_DISCENTE": "dt_matricula",
    "DT_SITUACAO_DISCENTE": "dt_situacao",
    "QT_MES_TITULACAO": "meses_titulacao",
}

COLUNAS_PESSOAIS_CAPES = [
    "NM_DISCENTE", "NR_DOCUMENTO_DISCENTE", "TP_DOCUMENTO_DISCENTE",
    "AN_NASCIMENTO_DISCENTE", "NM_ORIENTADOR_PRINCIPAL", "NM_TESE_DISSERTACAO",
]
