# Credenciamento Docente · ME315

Site em **Python (Flask) + SQLite** para o docente descobrir os 4 artigos que
maximizam a sua pontuação para o credenciamento, conforme o `Tema_ME315.pdf`.
Ele cruza o Currículo Lattes (XML ou ZIP) com o SCImago Journal Rank (SJR).

## Como abrir

1. Instale o **Python 3.10 ou mais novo** (https://www.python.org/downloads/).
   No Windows, marque **"Add python.exe to PATH"** na primeira tela do instalador.
   O atalho "python" da Microsoft Store não serve: se o CMD disser "Python não foi
   encontrado; executar sem argumentos para instalar do Microsoft Store", é porque
   o Python ainda não está instalado.
2. Coloque os CSVs do SJR na pasta `dados/` (`scimagojr 2016.csv`, ..., `scimagojr 2025.csv`).
3. Abra o site:
   - **Windows:** dois cliques em `iniciar.bat`
   - **Mac:** dois cliques em `iniciar.command` (na primeira vez: botão direito → Abrir)
   - **Linux:** `sh iniciar.sh`
4. O navegador abre em `http://127.0.0.1:5050`. Senha geral: **`docentes-unicamp-2026`**.

Na primeira vez, o programa instala o Flask e o pandas e monta o banco
`credenciamento.sqlite`, o que leva menos de 1 minuto com 10 anos de SJR.
Depois disso, ele abre na hora. Se um CSV novo for colocado em `dados/`, só esse
ano é importado na próxima abertura.

Sem os scripts, dá para rodar à mão:

```
pip install -r requirements.txt
python app.py
```

## Telas

| Tela | O que faz |
|---|---|
| Entrada | Pede só a senha geral da instituição |
| 1. Enviar o Lattes | Lê o `.xml` ou o `.zip` exportado do Lattes |
| 2. Situações especiais | Mostra as licenças lidas do XML, permite adicionar ou remover licenças, marcar PcD e escolher o ano da solicitação |
| 3. Resultado | Período de análise, pᵢ de cada artigo, os 4 escolhidos, a soma e a situação final |
| Relatório | Versão para imprimir ou salvar em PDF |
| Onde publicar | Revistas da área do docente pela média e pela constância do percentil |
| Ranking de revistas | Ranking por ano, área, categoria e nome |

## Regras implementadas

**Artigo X.** A pontuação é Σ pᵢ·I(pᵢ ≥ 0,25) para até 4 artigos, com mínimo de 1,25.

- O **percentil** de uma revista numa categoria e num ano é o nº de revistas da
  categoria com SJR ≤ ao dela, dividido pelo total de revistas da categoria.
  A melhor revista fica com 1. Esse cálculo concorda com os quartis do próprio
  SJR em 99% dos casos.
- O **pᵢ** é o maior percentil da revista entre todas as suas categorias e todos
  os anos do período.
- A ligação entre artigo e revista é feita pelo **ISSN**.

**Artigo Y.** O período base vai do ano da solicitação − 4 até o ano da solicitação − 1.

- Parentalidade ou PcD: **+2 anos** (total de 6). As duas não se acumulam.
- Licença médica: **+ a duração**, arredondada para cima em anos. Soma por cima das outras.
- Só contam licenças que tenham algum dia dentro do período base.

Se o banco não tiver o SJR de algum ano do período, a tela avisa quais anos
faltam e o cálculo usa os anos disponíveis.

## Currículos de teste

A pasta `exemplos_lattes/` tem 7 currículos Lattes fictícios, cada um com um caso
diferente: folgado, abaixo do mínimo, licença-maternidade, licença médica, PcD,
revistas fora do SJR e um caso combinado. O resultado esperado de cada um está em
`exemplos_lattes/LEIA-ME.md`.

## Organização do código

```
app.py              rotas do site (telas, login, envio de arquivos)
config.py           senha, caminhos e constantes das regras
banco.py            lê os CSVs do SJR, executa os arquivos .sql e calcula o percentil
lattes.py           lê o XML/ZIP do Lattes
credenciamento.py   regras do credenciamento: pᵢ, os 4 melhores, soma, rankings
sql/                manipulação do banco (7 arquivos)
templates/          páginas HTML (Jinja)
static/estilo.css   visual (ver DESIGN.md)
dados/              CSVs do SJR
```

**Divisão Python × SQL.** O SQL faz a manipulação do banco: cria as tabelas,
passa os dados dos CSVs para elas, separa os ISSNs e as categorias e faz consultas
simples, usando só o conteúdo das aulas (CREATE TABLE, INSERT, DELETE, SELECT,
WHERE, DISTINCT, BETWEEN, LIKE, SUBSTR, LENGTH, TRIM, ORDER BY, GROUP BY, HAVING,
INNER JOIN e UNION). O Python lê os arquivos, quebra as células com várias
categorias em linhas e faz as contas: percentil, pᵢ de cada artigo, os 4 melhores,
a soma, as regras do Artigo Y, os rankings e a tela "Onde publicar".

| Arquivo | Para que serve |
|---|---|
| `01_criar_tabelas_sjr.sql` | Cria as tabelas do SJR (revista por ano, ISSNs, categorias, áreas e as tabelas resumo) |
| `02_criar_tabelas_docente.sql` | Cria as tabelas do Lattes (docente, artigo, licença) e a tabela onde o Python guarda o percentil |
| `03_importar_sjr.sql` | Passa os dados lidos do CSV para as tabelas: separa os ISSNs com `SUBSTR`, o nome e o quartil das categorias com `SUBSTR`/`LIKE` |
| `04_atualizar_resumos.sql` | Refaz as tabelas `revista` (`GROUP BY`) e `revista_issn` (`DISTINCT`) |
| `05_indices.sql` | Índices: só deixam as buscas mais rápidas |
| `06_consultas_revistas.sql` | Consultas sobre as revistas (listas de áreas e categorias, revistas por categoria, área e ano) |
| `07_consultas_docente.sql` | Gravação do Lattes e consultas sobre os artigos e as licenças do docente |

Os arquivos `06` e `07` reúnem várias consultas; cada uma começa com uma linha
`-- [nome]` e o Python chama a consulta por esse nome.

O arquivo `trabalho_sql_credenciamento.qmd` (na pasta do trabalho, ao lado desta)
mostra, em R com DBI e RSQLite, a criação das tabelas e a manipulação dos dados do
SJR (arquivos 01, 03 e 04) e um exemplo do cálculo da pontuação em SQL.

## Exemplo: Lattes do Prof. Trucios (solicitação em 2026)

| | |
|---|---|
| Período base | 2022–2025 |
| Licença-paternidade em 2023 | +2 anos → período **2020–2025** (a licença de 2026 fica fora) |
| Artigos no período | 7, sendo 4 em revistas do SJR (a Revista Brasileira de Finanças não é indexada) |
| pᵢ dos 4 melhores | 0,998 (J. Business & Econ. Statistics) + 0,934 (Int. J. Forecasting) + 0,891 (Econometrics and Statistics) + 0,798 (J. Forecasting) |
| Pontuação | **3,622** ≥ 1,25 → atinge o mínimo |

## Publicar na internet (Render)

A pasta tem um `Dockerfile` que instala Flask, pandas e gunicorn e monta o
`credenciamento.sqlite` durante o build, a partir dos CSVs de `dados/`.

No Render: **New → Web Service**, escolher o repositório, **Root Directory**
`site_credenciamento`, **Language** Docker, **Instance Type** Free.
A senha pode ser trocada pela variável de ambiente `SENHA_GERAL`
(sem ela, vale `docentes-unicamp-2026`). O Render define a porta pela variável `PORT`.
