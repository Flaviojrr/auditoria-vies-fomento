variable "aiven_token" {
  description = "Token da Aiven"
  type        = string
  sensitive   = true
}

variable "projeto" {
  description = "Nome do projeto na Aiven"
  type        = string
}

variable "nuvem" {
  description = "Nuvem onde o banco vai ficar"
  type        = string
  default     = "do-nyc"
}
