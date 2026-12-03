# Trabalho Final ME315 · Banco de Dados para Credenciamento

**Site online:**https://me315a-trabalho-final.onrender.com/
**Senha geral:** `docentes-unicamp-2026`  
(No plano gratuito o site "dorme" sem uso; a primeira visita pode levar cerca de 1 minuto para abrir.)

> **Versão do GitHub:** para caber no limite de upload, os CSVs do SJR estão só em
> `site_credenciamento/dados/`, compactados (`.csv.gz`). Para rodar o site ou o `.qmd` no
> computador, descompacte-os (no Windows, com o 7-Zip) e coloque uma cópia em
> `Banco de Dados/Revistas Cientificas/`. O zip entregue já vem com tudo descompactado.

```
TRABALHO FINAL ME315 - BANCO DE DADOS PARA CREDENCIAMENTO

Hannah Nakamura (249491)
Luiz Fernando Celin (174575)
Gabriel Furlan (220296)
Mariana Zamith (193739)
Arthur Davi Prado de Lima (223062)


CONTEÚDO DA PASTA

  trabalho_sql_credenciamento.qmd   documento em Quarto com o código R + SQL
  trabalho_sql_credenciamento.html  o mesmo documento já compilado (abre no navegador)
  Banco de Dados/                   dados usados pelo .qmd
      Revistas Cientificas/         scimagojr 2016.csv ... scimagojr 2025.csv
      Curriculo Lattes/             Lattes_Trucios.xml
  site_credenciamento/              site em Python + SQLite (com os mesmos CSVs em dados/)


1. DOCUMENTO QUARTO (.qmd)

Para só ver o resultado, abra o trabalho_sql_credenciamento.html no navegador.

Para compilar de novo:
  - É preciso ter o R, o Quarto (ou o RStudio, que já vem com ele) e os pacotes:
        install.packages(c("DBI", "RSQLite", "knitr", "rmarkdown"))
  - Abra o .qmd no RStudio e clique em "Render".
  - O .qmd precisa ficar nesta pasta, ao lado da pasta "Banco de Dados",
    porque lê os arquivos por esse caminho.
  - A compilação leva menos de 1 minuto e cria o arquivo credenciamento.sqlite
    (cerca de 250 MB) nesta pasta. Ele pode ser apagado depois.


2. SITE

  - É preciso ter o Python 3.10 ou mais novo (https://www.python.org/downloads/).
    No Windows, marque "Add python.exe to PATH" na instalação.
  - Abra a pasta site_credenciamento e dê dois cliques em:
        Windows: iniciar.bat
        Mac:     iniciar.command (na primeira vez: botão direito > Abrir)
        Linux:   sh iniciar.sh
  - Na primeira vez ele instala o Flask e o pandas e monta o banco (menos de 1 minuto).
  - O navegador abre em http://127.0.0.1:5050
  - Senha geral: docentes-unicamp-2026
  - Para testar, envie o Lattes_Trucios.xml (pasta Banco de Dados/Curriculo Lattes)
    ou um dos currículos de site_credenciamento/exemplos_lattes.
    Com solicitação em 2026, o Prof. Trucíos fica com pontuação 3,622.

Mais detalhes do site em site_credenciamento/README.md.
```
