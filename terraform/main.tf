terraform {
  required_providers {
    aiven = {
      source  = "aiven/aiven"
      version = "~> 4.0"
    }
  }
}

# O token da Aiven vem de uma variável de ambiente (TF_VAR_aiven_token), não fica no código
provider "aiven" {
  api_token = var.aiven_token
}

# Banco PostgreSQL no plano gratuito
resource "aiven_pg" "banco" {
  project      = var.projeto
  service_name = "pg-auditoria-fomento"
  plan         = "free-1-1gb"
  cloud_name   = var.nuvem
}

# Banco de dados do projeto
resource "aiven_pg_database" "fomento" {
  project       = var.projeto
  service_name  = aiven_pg.banco.service_name
  database_name = "fomento_pesquisa"
}

# Usuário que o painel usa (ele só vai ter permissão de leitura)
resource "aiven_pg_user" "painel" {
  project      = var.projeto
  service_name = aiven_pg.banco.service_name
  username     = "dashboard_reader"
}
