# Auditoria de Viés Étnico-Gênero em Fomento à Pesquisa Científica

Projeto da disciplina **Big Data e Analytics**
Aluno: Flavio Cerqueira Santos Junior

Painel online: `COLOCAR O LINK DO STREAMLIT AQUI`

## 1. Sobre o projeto

O CNPq e a CAPES pagam bolsas de pesquisa (iniciação científica, mestrado, doutorado e a bolsa de
Produtividade em Pesquisa, a **PQ**, que é o topo da carreira de pesquisador).

A pergunta do projeto é: **mulheres e pessoas negras recebem bolsas na mesma proporção e têm a mesma chance
de aprovação que homens brancos?**

A análise é **interseccional**: eu cruzo sexo com raça (ex.: "mulher negra"), porque olhando só sexo ou só
raça o grupo mais prejudicado pode não aparecer.

Está ligado às ODS 5 (Igualdade de Gênero) e 18 (Igualdade Étnico-Racial).

## 2. Arquitetura

```mermaid
flowchart LR
    A[CNPq - Painel de Fomento<br>CSV/XLSX] --> D
    B[CNPq - Bolsas PQ<br>CSV/XLSX] --> D
    C[CAPES - Discentes<br>CSV] --> D
    D[ETL em Python/Pandas<br>pasta etl/] --> E[(PostgreSQL na Aiven<br>plano gratuito 1 GB<br>criado com Terraform)]
    E --> F[Painel Streamlit<br>Streamlit Cloud]
```

- **ETL:** Python com Pandas (pasta `etl/`)
- **Banco:** PostgreSQL da Aiven, plano gratuito, criado com Terraform (pasta `terraform/`)
- **Painel:** Streamlit + Plotly, publicado no Streamlit Cloud (pasta `dashboard/`)

## 3. Dados utilizados

| Base | O que tem | Formato | Período |
|---|---|---|---|
| CNPq – Painel de Fomento | Bolsas e auxílios pagos por ano, modalidade, área, UF, sexo e cor/raça | CSV/XLSX exportado do painel | 2013 a 2024 |
| CNPq – Painel de Chamadas PQ | Propostas de bolsa PQ enviadas e aprovadas, com sexo e cor/raça | CSV/XLSX exportado do painel | 2013 a 2023 |
| CAPES – Discentes da Pós-Graduação | Um registro por aluno de mestrado/doutorado por ano | CSV (separado por `;`) | 2021 a 2024 |

Onde baixar:
- CNPq: https://www.gov.br/cnpq/pt-br/acesso-a-informacao/dados-abertos/paineis-de-dados
- CAPES (página): https://dadosabertos.capes.gov.br/dataset/2021-a-2024-discentes-da-pos-graduacao-stricto-sensu-do-brasil
- CAPES (arquivos usados):
  - 2021: https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/fda8010e-d5db-4f00-a159-7940b3197d50/download/br-capes-colsucup-discentes-2021-2025-03-31.csv
  - 2022: https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/a633b62f-bff1-479e-b546-9d961151bf59/download/br-capes-colsucup-discentes-2022-2025-03-31.csv
  - 2023: https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/9834def9-859e-4f6f-b41e-dd84829e585f/download/br-capes-colsucup-discentes-2023-2025-03-31.csv
  - 2024: https://dadosabertos.capes.gov.br/dataset/c6bd4dca-a0fb-499a-9f7f-df0740563333/resource/8afca354-18d5-4b6c-9158-2695fb26ad86/download/br-capes-colsucup-discentes-2024-2025-12-01.csv

Os arquivos originais ficam em `data/raw/`. Os da CAPES passam de 100 MB (limite do GitHub), por isso
não estão no repositório. Para baixar, é só rodar `python etl/baixar_capes.py`.

**Problema encontrado:** a base da CAPES de 2021 a 2024 **não tem sexo nem raça**, mas tem o nome e o CPF
(mascarado) dos alunos. Por isso:
- o cruzamento sexo × raça é feito com os dados do **CNPq**;
- a CAPES é usada para mostrar o **contexto da formação** (quantos se titulam, quantos desistem e quanto
  tempo demora), por região, área e faixa etária;
- as colunas com dados pessoais da CAPES não são lidas.

## 4. Os 5 V's

| V | No projeto |
|---|---|
| **Volume** | A CAPES tem cerca de 430 mil linhas por ano (1,7 milhão nos 4 anos) e 37 colunas. O banco gratuito só tem 1 GB. Solução: leio o arquivo em pedaços (chunks), só as colunas que preciso, filtro o período e **agrupo os dados antes de salvar**. O banco guarda totais por grupo, não cada aluno. |
| **Variedade** | Arquivos em CSV com `;` e com `,`, em UTF-8 e em latin-1, e arquivos Excel. Os nomes das colunas mudam entre arquivos ("Cor ou Raça", "Cor/Raça"). |
| **Velocidade** | Os dados mudam pouco (são publicados uma vez por ano), então uso processamento em **lote (batch)**: o ETL é rodado de novo quando sai uma base nova. |
| **Veracidade** | Tirei linhas duplicadas, valores negativos ou vazios, anos fora do período e tempos de titulação impossíveis. Tudo que é removido fica registrado no arquivo `data/processed/resumo_tratamento.csv`. |
| **Valor** | Indicadores de igualdade: participação de mulheres e negros, valor médio recebido e a chance de aprovação comparada com o homem branco. |

## 5. Tipos de dados

- **Estruturados:** os arquivos CSV e Excel (tabelas com colunas fixas). É o que o projeto usa.
- **Semiestruturados:** a CAPES também oferece os mesmos dados por uma API em JSON. Optei pelo CSV porque é o arquivo completo e oficial de cada ano.
- **Não estruturados:** o título da tese e os nomes (texto livre). Não foram usados: não ajudam a responder a pergunta e são dados pessoais.

## 6. LGPD

- Os dados são públicos, divulgados pelos próprios órgãos.
- Cor/raça é dado sensível pela LGPD, então só uso de forma **agrupada** (totais por grupo).
- Colunas da CAPES que **não são lidas**: nome do aluno, CPF, tipo de documento, ano de nascimento, nome do
  orientador e título da tese.
- O ID da pessoa é usado só para tirar duplicadas e depois é descartado; não vai para o banco.
- Grupos com menos de 5 casos não têm a taxa mostrada no painel, para ninguém ser identificado.

## 7. Tratamento dos dados

| Problema | O que eu fiz | Por quê |
|---|---|---|
| Arquivo da CAPES grande | Leitura em pedaços de 100 mil linhas, só as colunas necessárias, e agrupamento | Caber no banco de 1 GB e na memória |
| Dinheiro como texto ("R$ 1.234,56") | Converti para número e salvei como NUMERIC | Para poder somar |
| Datas da CAPES no formato "11MAR2024:00:00:00" | Fiz uma função para converter (o mês vem em inglês) | Calcular o tempo até o título |
| Tempo de titulação zerado | Calculei pela diferença entre as datas | Não perder o dado |
| Tempo de titulação menor que 6 ou maior que 120 meses | Descartei | Erro de cadastro |
| Sexo como "F", "M", "Feminino"... | Padronizei para Feminino / Masculino / Não informado | Agrupar certo |
| Raça vazia ou "Não desejo declarar" | Virou "Não declarada" | Não inventei a raça de ninguém |
| Textos em maiúsculo e minúsculo misturados | Deixei tudo em maiúsculo | "Ciências Humanas" e "CIÊNCIAS HUMANAS" virarem o mesmo |
| Linhas repetidas | Removi | Não contar duas vezes |
| Valor pago vazio ou negativo (estorno) | Removi | Valor inválido |
| Anos fora de 2013–2024 | Removi | Recorte do projeto |
| Mais aprovadas do que submetidas | Removi | Dado inconsistente |

**Versão original:** arquivos em `data/raw/`. **Versão tratada:** arquivos CSV em `data/processed/`.
O arquivo `data/processed/resumo_tratamento.csv` mostra, para cada arquivo original, quantas linhas foram
lidas, quantas foram removidas (e por quê) e quantas sobraram.

## 8. Modelagem do banco

Usei um **modelo estrela**: tabelas **fato** com os números e tabelas **dimensão** com as descrições.

```mermaid
erDiagram
    dim_perfil ||--o{ fato_fomento : ""
    dim_perfil ||--o{ fato_demanda_pq : ""
    dim_localidade ||--o{ fato_fomento : ""
    dim_localidade ||--o{ fato_demanda_pq : ""
    dim_localidade ||--o{ fato_formacao : ""
    dim_area ||--o{ fato_fomento : ""
    dim_area ||--o{ fato_demanda_pq : ""
    dim_area ||--o{ fato_formacao : ""
    dim_modalidade ||--o{ fato_fomento : ""
    dim_nivel ||--o{ fato_demanda_pq : ""
```

As tabelas são criadas pelo arquivo `etl/schema.sql`. O Python envia os dados tratados para tabelas
temporárias e o arquivo `etl/carga.sql` passa para o modelo estrela.

Quantidade de dados no banco (o `main.py` mostra esses números no final da carga):

| Tabela | Linhas |
|---|---|
| fato_fomento | |
| fato_demanda_pq | |
| fato_formacao | |
| Tamanho do banco | MB |


### Por que PostgreSQL (relacional)?
- Os dados são tabelas com colunas fixas.
- O painel faz somas e agrupamentos (`SUM`, `GROUP BY`) e junta tabelas (`JOIN`), que é o forte do SQL.
- Dá para garantir regras no próprio banco, como `qtd_aprovadas <= qtd_submetidas`.
- Um banco NoSQL (como o OpenSearch) seria útil para buscar em textos, e eu não uso textos.

## 9. Dicionário de dados

**dim_perfil**
| Campo | Tipo | Descrição |
|---|---|---|
| sexo | VARCHAR | Feminino, Masculino ou Não informado |
| cor_raca | VARCHAR | Branca, Preta, Parda, Amarela, Indígena ou Não declarada |
| grupo_racial | VARCHAR | Igual à cor/raça, mas Preta + Parda = Negra |
| perfil | VARCHAR | Junção de sexo e raça, ex.: "Mulher negra" |

**dim_localidade:** uf, regiao · **dim_area:** grande_area, area · **dim_modalidade:** modalidade, categoria · **dim_nivel:** nivel (nível da bolsa PQ)

**fato_fomento** (CNPq – bolsas pagas)
| Campo | Tipo | Descrição |
|---|---|---|
| ano | SMALLINT | Ano do pagamento |
| qtd_beneficiarios | NUMERIC(12,2) | Pessoas que receberam. Pode ser quebrado (o CNPq conta 0,5 para quem tem 2 processos no ano) |
| valor_pago | NUMERIC(16,2) | Valor pago em R$ |

**fato_demanda_pq** (CNPq – chamadas da bolsa PQ)
| Campo | Tipo | Descrição |
|---|---|---|
| ano | SMALLINT | Ano da chamada |
| qtd_submetidas | INT | Propostas enviadas |
| qtd_aprovadas | INT | Propostas aprovadas (parecer FV) |

**fato_formacao** (CAPES)
| Campo | Tipo | Descrição |
|---|---|---|
| ano | SMALLINT | Ano |
| grau_academico | VARCHAR | Mestrado, Doutorado, Mestrado Profissional |
| faixa_etaria | VARCHAR | Faixa de idade |
| qtd_discentes | INT | Alunos |
| qtd_ingressantes | INT | Alunos que entraram no ano |
| qtd_titulados | INT | Alunos que se formaram |
| qtd_evadidos | INT | Alunos que abandonaram ou foram desligados |
| soma_meses / qtd_com_meses | INT | Para calcular o tempo médio até o título |


## 10. Regras de negócio

| Código | Regra | Como calcula |
|---|---|---|
| RN01 | Grupo racial | Preta + Parda = Negra (padrão do IBGE) |
| RN02 | Perfil | Sexo + grupo racial, ex.: "Mulher negra". O grupo de comparação é o **Homem branco** |
| RN03 | Regra dos 4/5 | Taxa de aprovação do grupo ÷ taxa do homem branco. **Abaixo de 0,80 = indício de viés** |
| RN04 | Participação | Beneficiários do grupo ÷ total de beneficiários |
| RN05 | Valor médio | Valor pago ÷ beneficiários |
| RN06 | Taxa de aprovação PQ | Aprovadas ÷ submetidas |
| RN07 | Grupos pequenos | Menos de 5 casos: a taxa não é mostrada |
| RN08 | Taxa de titulação | Titulados ÷ (titulados + evadidos) |
| RN09 | Taxa de evasão | Evadidos ÷ (titulados + evadidos) |
| RN10 | Tempo médio até o título | Soma dos meses ÷ quantidade de titulados |

As regras estão em `dashboard/regras.py` e em `etl/views.sql` (views `vw_taxa_aprovacao`, `vw_regra_4_5` e `vw_valor_medio`).

A regra dos 4/5 é usada em auditorias de processos seletivos. Ela mostra **onde investigar**, mas sozinha não
prova discriminação, porque a diferença pode ter outras causas (área, nível pedido, produção científica).

## 11. Painel

- **4 KPIs:** % de mulheres entre os bolsistas, % de negros entre os bolsistas, regra dos 4/5 da mulher
  negra e % de raça não declarada.
- **Filtros cruzados** (valem para o painel todo): período, região, estado, sexo, grupo racial, grande área
  e faixa etária (esta só para a aba da CAPES, porque o CNPq não tem idade).
- **Seletor de métrica:** cada aba tem uma lista para trocar o que o gráfico mostra (ex.: valor médio,
  valor total ou número de beneficiários).
- **Drill-down:** escolher uma grande área e ver as áreas dentro dela; escolher uma região e ver os estados.
- **Abas:** Fomento (CNPq), Auditoria das bolsas PQ e Formação (CAPES).

## 12. Infraestrutura e segurança

O Terraform cria na Aiven:
- um banco PostgreSQL no plano gratuito (`free-1-1gb`);
- o banco `fomento_pesquisa`;
- o usuário `dashboard_reader`, que o painel usa e que só tem permissão de **leitura**.

Senhas e chaves:
- o token da Aiven fica na variável de ambiente `TF_VAR_aiven_token`;
- a URL do banco fica no arquivo `.env` (no meu computador) e nos Secrets do Streamlit Cloud;
- `.env`, `terraform.tfvars` e `terraform.tfstate` estão no `.gitignore` e não vão para o GitHub.

## 13. Como executar

Precisa de: Python 3.11 ou mais novo, Terraform, conta na Aiven, conta no Streamlit Cloud e no GitHub.

**1. Instalar as bibliotecas**
```bash
pip install -r requirements.txt
```
Copie o `.env.example` para `.env`.

**2. Criar o banco com Terraform**
```bash
cd terraform
export TF_VAR_aiven_token="SEU_TOKEN"     # no Windows PowerShell: $env:TF_VAR_aiven_token="SEU_TOKEN"
cp terraform.tfvars.example terraform.tfvars   # coloque o nome do seu projeto da Aiven
terraform init
terraform apply
terraform output -raw url_etl        # copie para DATABASE_URL no .env
terraform output -raw url_painel     # guarde para o passo 6
cd ..
```

**3. Baixar os dados**
- CAPES: `python etl/baixar_capes.py` (baixa os 4 arquivos para `data/raw/capes_discentes/`).
- CNPq: abra os painéis do CNPq, exporte os dados (menu "..." do gráfico → Exportar dados) e salve em
  `data/raw/cnpq_fomento/` e `data/raw/cnpq_demanda_pq/`. Se o nome de alguma coluna for diferente,
  adicione no `etl/config.py`.

**4. Rodar o ETL**
```bash
python etl/main.py
```

**5. Ver o painel no computador**
```bash
streamlit run dashboard/app.py
```

**6. Publicar o painel**
No Streamlit Cloud: New app → escolher o repositório → arquivo `dashboard/app.py` → em Secrets colocar
`DATABASE_URL = "url do painel"`.


## 14. Estrutura das pastas

```
etl/
  config.py          configurações (período, pastas, nomes das colunas)
  funcoes.py         funções de limpeza
  tratar_cnpq.py     tratamento dos dados do CNPq
  tratar_capes.py    tratamento dos dados da CAPES
  carregar.py        envio para o banco
  main.py            programa principal
  baixar_capes.py    download dos arquivos da CAPES
  schema.sql         criação das tabelas
  carga.sql          montagem do modelo estrela
  views.sql          views das regras de negócio
terraform/           main.tf, variables.tf, outputs.tf
dashboard/           app.py (painel) e regras.py
data/raw/            arquivos originais (versão original)
data/processed/      base tratada e resumo do tratamento
```

## 15. Limitações

- A CAPES 2021–2024 não tem sexo nem raça.
- Os dados do CNPq dependem da exportação manual dos painéis.
- Muitas pessoas não declaram a raça no Lattes, o que diminui a precisão.
- A regra dos 4/5 é um alerta, não uma prova.
