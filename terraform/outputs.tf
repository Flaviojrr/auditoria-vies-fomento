output "host" {
  value = aiven_pg.banco.service_host
}

output "porta" {
  value = aiven_pg.banco.service_port
}

# URL com o usuário administrador (usada pelo ETL)
output "url_etl" {
  value     = "postgresql://${aiven_pg.banco.service_username}:${aiven_pg.banco.service_password}@${aiven_pg.banco.service_host}:${aiven_pg.banco.service_port}/fomento_pesquisa?sslmode=require"
  sensitive = true
}

# URL com o usuário do painel (só leitura)
output "url_painel" {
  value     = "postgresql://${aiven_pg_user.painel.username}:${aiven_pg_user.painel.password}@${aiven_pg.banco.service_host}:${aiven_pg.banco.service_port}/fomento_pesquisa?sslmode=require"
  sensitive = true
}
