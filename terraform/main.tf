terraform {
  required_providers {
    aiven = {
      source  = "aiven/aiven"
      version = "~> 4.0"
    }
  }
}

provider "aiven" {
  api_token = var.aiven_token
}

resource "aiven_pg" "banco" {
  project      = var.projeto
  service_name = "pg-auditoria-fomento"
  plan         = "free-1-1gb"
  cloud_name   = var.nuvem
}

resource "aiven_pg_database" "fomento" {
  project       = var.projeto
  service_name  = aiven_pg.banco.service_name
  database_name = "fomento_pesquisa"
}

resource "aiven_pg_user" "painel" {
  project      = var.projeto
  service_name = aiven_pg.banco.service_name
  username     = "dashboard_reader"
}
