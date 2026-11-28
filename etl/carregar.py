# Carga dos dados tratados no PostgreSQL da Aiven

import os
from sqlalchemy import create_engine, text

import config


def conectar():
    # A senha NÃO fica no código. Ela vem do arquivo .env (que não vai pro GitHub)
    url = os.getenv("DATABASE_URL")
    if url is None:
        print("ERRO: defina DATABASE_URL no arquivo .env")
        exit()
    # A Aiven passa a URL começando com postgres://, o SQLAlchemy precisa de postgresql://
    url = url.replace("postgres://", "postgresql://", 1)
    return create_engine(url)


def rodar_arquivo_sql(conexao, nome_arquivo):
    arquivo = open(os.path.join("etl", nome_arquivo), encoding="utf-8")
    comandos = arquivo.read()
    arquivo.close()
    conexao.execute(text(comandos))


def carregar(fomento, demanda, formacao):
    banco = conectar()

    with banco.begin() as conexao:
        print("Criando as tabelas...")
        rodar_arquivo_sql(conexao, "schema.sql")

        print("Enviando os dados para tabelas temporárias...")
        fomento.to_sql("stg_fomento", conexao, schema="fomento", if_exists="replace", index=False)
        demanda.to_sql("stg_demanda", conexao, schema="fomento", if_exists="replace", index=False)
        formacao.to_sql("stg_formacao", conexao, schema="fomento", if_exists="replace", index=False)

        print("Montando o modelo estrela...")
        rodar_arquivo_sql(conexao, "carga.sql")
        rodar_arquivo_sql(conexao, "views.sql")

        # O usuário do painel só pode LER os dados
        usuario_painel = os.getenv("DASHBOARD_DB_USER")
        if usuario_painel:
            conexao.execute(text("GRANT USAGE ON SCHEMA fomento TO " + usuario_painel))
            conexao.execute(text("GRANT SELECT ON ALL TABLES IN SCHEMA fomento TO " + usuario_painel))

    # Confere o tamanho do banco (limite do plano gratuito) e quantas linhas foram gravadas
    with banco.connect() as conexao:
        tamanho = conexao.execute(text("SELECT pg_database_size(current_database()) / 1024.0 / 1024.0")).scalar()
        print("Tamanho do banco:", round(float(tamanho), 2), "MB")
        if tamanho > config.LIMITE_BANCO_MB:
            print("ATENÇÃO: o banco passou de", config.LIMITE_BANCO_MB, "MB! Diminua o período no config.py")
        for tabela in ["fato_fomento", "fato_demanda_pq", "fato_formacao"]:
            linhas = conexao.execute(text("SELECT COUNT(*) FROM fomento." + tabela)).scalar()
            print(tabela, ":", linhas, "linhas")
