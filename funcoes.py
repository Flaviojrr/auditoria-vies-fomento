# Funções de limpeza usadas pelos scripts de tratamento

import os
import pandas as pd
from datetime import date

import config


def descobrir_separador(caminho, encoding):
    # Olha a primeira linha do arquivo para ver se o separador é TAB, ; ou ,
    arquivo = open(caminho, encoding=encoding)
    primeira_linha = arquivo.readline()
    arquivo.close()
    if "\t" in primeira_linha:
        return "\t"
    if primeira_linha.count(";") > primeira_linha.count(","):
        return ";"
    return ","


def descobrir_encoding(caminho):
    # Arquivos do governo às vezes vêm em latin-1 ou utf-16 em vez de utf-8
    arquivo = open(caminho, "rb")
    comeco = arquivo.read(2)
    arquivo.close()
    if comeco == b"\xff\xfe" or comeco == b"\xfe\xff":
        return "utf-16"
    try:
        arquivo = open(caminho, encoding="utf-8")
        arquivo.read(100000)
        arquivo.close()
        return "utf-8"
    except UnicodeDecodeError:
        return "latin-1"


def ler_arquivo(caminho, colunas_desejadas):
    # Lê um CSV ou Excel e devolve só as colunas que interessam, já renomeadas.
    # colunas_desejadas é um dicionário {nome no arquivo em minúsculo: meu nome}
    # O CSV é lido em pedaços (chunks) para não ocupar muita memória.

    if caminho.endswith(".xlsx"):
        tabela = pd.read_excel(caminho, dtype=str)
        return renomear_colunas(tabela, colunas_desejadas)

    encoding = descobrir_encoding(caminho)
    separador = descobrir_separador(caminho, encoding)

    pedacos = []
    leitor = pd.read_csv(caminho, sep=separador, encoding=encoding, dtype=str, chunksize=config.TAMANHO_BLOCO)
    for pedaco in leitor:
        pedaco = renomear_colunas(pedaco, colunas_desejadas)
        pedacos.append(pedaco)
    return pd.concat(pedacos)


def renomear_colunas(tabela, colunas_desejadas):
    # Troca o nome das colunas e joga fora as que não estão no dicionário
    novos_nomes = {}
    for coluna in tabela.columns:
        nome = coluna.strip().lower()
        if nome in colunas_desejadas and colunas_desejadas[nome] not in novos_nomes.values():
            novos_nomes[coluna] = colunas_desejadas[nome]
    tabela = tabela.rename(columns=novos_nomes)
    return tabela[list(novos_nomes.values())]


def listar_arquivos(pasta):
    # Lista os arquivos .csv e .xlsx de uma pasta
    arquivos = []
    if not os.path.exists(pasta):
        return arquivos
    for nome in sorted(os.listdir(pasta)):
        if nome.endswith(".csv") or nome.endswith(".xlsx"):
            arquivos.append(os.path.join(pasta, nome))
    return arquivos


def limpar_dinheiro(valor):
    # Transforma "R$ 1.234.567,89" em 1234567.89
    if pd.isna(valor):
        return None
    texto = str(valor).replace("R$", "").replace(" ", "").strip()
    if texto == "" or texto == "-":
        return None
    if "," in texto:
        # formato brasileiro: ponto separa milhar e vírgula separa os centavos
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return round(float(texto), 2)
    except ValueError:
        return None


def limpar_ano(valor):
    # Transforma o ano em número inteiro. Se não der, devolve None
    try:
        return int(str(valor)[:4])
    except ValueError:
        return None


def padronizar_sexo(valor):
    texto = str(valor).strip().upper()
    if texto in ["F", "FEMININO", "MULHER"]:
        return "Feminino"
    if texto in ["M", "MASCULINO", "HOMEM"]:
        return "Masculino"
    return "Não informado"


def padronizar_raca(valor):
    texto = str(valor).strip().upper()
    if texto in ["BRANCA", "BRANCO"]:
        return "Branca"
    if texto in ["PRETA", "PRETO"]:
        return "Preta"
    if texto in ["PARDA", "PARDO"]:
        return "Parda"
    if texto in ["AMARELA", "AMARELO"]:
        return "Amarela"
    if texto in ["INDÍGENA", "INDIGENA"]:
        return "Indígena"
    # "Não desejo declarar", vazio ou qualquer outra coisa
    return "Não declarada"


def grupo_racial(raca):
    # Regra RN01: população negra = pretos + pardos (padrão do IBGE)
    if raca == "Preta" or raca == "Parda":
        return "Negra"
    return raca


def montar_perfil(sexo, grupo):
    # Regra RN02: junta sexo e raça em um rótulo só, ex: "Mulher negra"
    if sexo == "Não informado":
        return "Sexo não informado"
    if sexo == "Feminino":
        pessoa = "Mulher"
    else:
        pessoa = "Homem"

    if grupo == "Não declarada":
        return pessoa + " (raça não declarada)"

    # concordância: branco/branca, negro/negra, amarelo/amarela
    palavras = {
        "Branca": ["branco", "branca"],
        "Negra": ["negro", "negra"],
        "Amarela": ["amarelo", "amarela"],
        "Indígena": ["indígena", "indígena"],
    }
    if sexo == "Masculino":
        return pessoa + " " + palavras[grupo][0]
    return pessoa + " " + palavras[grupo][1]


def padronizar_texto(valor):
    # "Ciências Humanas " e "CIÊNCIAS HUMANAS" viram a mesma coisa: tudo maiúsculo e sem espaço sobrando
    if pd.isna(valor) or str(valor).strip() == "" or str(valor).upper() == "NÃO SE APLICA":
        return "NÃO INFORMADO"
    return str(valor).strip().upper()


UF_PARA_REGIAO = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte", "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}


# O CNPq escreve o nome do estado ("São Paulo") e não a sigla ("SP")
NOME_PARA_UF = {
    "ACRE": "AC", "AMAPÁ": "AP", "AMAZONAS": "AM", "PARÁ": "PA", "RONDÔNIA": "RO", "RORAIMA": "RR",
    "TOCANTINS": "TO", "ALAGOAS": "AL", "BAHIA": "BA", "CEARÁ": "CE", "MARANHÃO": "MA", "PARAÍBA": "PB",
    "PERNAMBUCO": "PE", "PIAUÍ": "PI", "RIO GRANDE DO NORTE": "RN", "SERGIPE": "SE", "DISTRITO FEDERAL": "DF",
    "GOIÁS": "GO", "MATO GROSSO": "MT", "MATO GROSSO DO SUL": "MS", "ESPÍRITO SANTO": "ES",
    "MINAS GERAIS": "MG", "RIO DE JANEIRO": "RJ", "SÃO PAULO": "SP", "PARANÁ": "PR",
    "RIO GRANDE DO SUL": "RS", "SANTA CATARINA": "SC",
}


def padronizar_uf(valor):
    texto = str(valor).strip().upper()
    if texto in UF_PARA_REGIAO:
        return texto
    if texto in NOME_PARA_UF:
        return NOME_PARA_UF[texto]
    return "NI"  # não informada ou exterior


def regiao_da_uf(uf):
    # Pego a região pela UF, porque a coluna de região vem escrita de jeitos diferentes
    if uf in UF_PARA_REGIAO:
        return UF_PARA_REGIAO[uf]
    return "Não informada"


MESES = {"JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
         "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12}


def converter_data_capes(valor):
    # A CAPES escreve as datas assim: "11MAR2024:00:00:00" (mês em inglês)
    # Também aceito o formato "11/03/2024"
    if pd.isna(valor):
        return None
    texto = str(valor).strip().upper()
    try:
        if "/" in texto:
            dia, mes, ano = texto[:10].split("/")
            return date(int(ano), int(mes), int(dia))
        dia = int(texto[0:2])
        mes = MESES[texto[2:5]]
        ano = int(texto[5:9])
        return date(ano, mes, dia)
    except (ValueError, KeyError):
        return None


def meses_entre(data_inicio, data_fim):
    if data_inicio is None or data_fim is None:
        return None
    return round((data_fim - data_inicio).days / 30.44)
