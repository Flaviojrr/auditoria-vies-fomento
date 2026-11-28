import os
import requests

import config

os.makedirs(config.PASTA_CAPES, exist_ok=True)

for ano in config.LINKS_CAPES:
    link = config.LINKS_CAPES[ano]
    destino = config.PASTA_CAPES + "/capes_discentes_" + str(ano) + ".csv"

    if os.path.exists(destino):
        print(ano, "já foi baixado")
        continue

    print("Baixando", ano, "...")
    resposta = requests.get(link, stream=True, timeout=300)
    if resposta.status_code != 200:
        print("Erro ao baixar", ano, "- o site respondeu", resposta.status_code)
        continue
    arquivo = open(destino, "wb")

    for parte in resposta.iter_content(chunk_size=1024 * 1024):
        arquivo.write(parte)
    arquivo.close()
    print(ano, "ok")
