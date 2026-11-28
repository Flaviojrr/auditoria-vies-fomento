# Programa principal do ETL
# Como rodar (na pasta principal do projeto):
#     python etl/main.py

import os

import pandas as pd

from dotenv import load_dotenv

import tratar_cnpq
import tratar_capes
import carregar
import config

load_dotenv()

print("=== 1. Tratando os dados do CNPq ===")
fomento, relatorio1 = tratar_cnpq.tratar_fomento()
demanda, relatorio2 = tratar_cnpq.tratar_demanda()

print("=== 2. Tratando os dados da CAPES ===")
formacao, relatorio3 = tratar_capes.tratar_capes()

if len(fomento) == 0 or len(demanda) == 0 or len(formacao) == 0:
    print("ERRO: falta arquivo em alguma pasta de data/raw. Veja o README.")
    exit()

relatorio = relatorio1 + relatorio2 + relatorio3
print("\nResumo do tratamento:")
for item in relatorio:
    print(item)

print("\n=== 3. Salvando a base tratada em", config.PASTA_SAIDA, "===")
os.makedirs(config.PASTA_SAIDA, exist_ok=True)
fomento.to_csv(config.PASTA_SAIDA + "/fomento_tratado.csv", index=False, sep=";", encoding="utf-8-sig")
demanda.to_csv(config.PASTA_SAIDA + "/demanda_pq_tratado.csv", index=False, sep=";", encoding="utf-8-sig")
formacao.to_csv(config.PASTA_SAIDA + "/formacao_capes_tratado.csv", index=False, sep=";", encoding="utf-8-sig")
# Resumo de quantas linhas entraram e saíram de cada arquivo original
pd.DataFrame(relatorio).to_csv(config.PASTA_SAIDA + "/resumo_tratamento.csv", index=False, sep=";", encoding="utf-8-sig")

print("\n=== 4. Carregando no banco ===")
carregar.carregar(fomento, demanda, formacao)
print("\nPronto!")
