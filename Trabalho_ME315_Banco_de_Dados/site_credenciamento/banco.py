"""
banco.py - monta e atualiza o banco SQLite a partir dos CSVs do SJR.

O SQL (pasta sql/) faz a manipulação do banco: cria as tabelas, passa os
dados dos CSVs para as tabelas, separa ISSNs e categorias e faz as consultas.
O Python lê os arquivos, quebra as células com várias categorias em linhas
e faz as contas (percentil, pontuação, rankings).

Os CSVs devem estar na pasta dados/ com o nome "scimagojr AAAA.csv".
Podem existir quantos anos o usuário tiver (3, 5, 10...). Quando um CSV
novo aparece, só esse ano é importado.
"""
import re
import sqlite3

import pandas as pd

import config


# ---------------------------------------------------------------------
# Funções básicas de conexão e leitura de SQL
# ---------------------------------------------------------------------
def conectar():
    """Abre o banco. Cada linha do resultado pode ser lida pelo nome da coluna."""
    con = sqlite3.connect(config.ARQUIVO_BANCO)
    con.row_factory = sqlite3.Row
    return con


def ler_sql(nome):
    """Lê o texto de um arquivo da pasta sql/."""
    caminho = config.PASTA_SQL / nome
    return caminho.read_text(encoding="utf-8")


def tirar_comentarios(texto):
    linhas = [l for l in texto.splitlines() if not l.strip().startswith("--")]
    return "\n".join(linhas)


def executar_arquivo(con, nome, parametros=None):
    """Executa todos os comandos de um arquivo .sql (separados por ';')."""
    for comando in tirar_comentarios(ler_sql(nome)).split(";"):
        if comando.strip():
            con.execute(comando, parametros or {})
    con.commit()


_consultas = {}


def comando(arquivo, nome):
    """Devolve o comando "-- [nome]" de um arquivo de consultas."""
    if arquivo not in _consultas:
        partes = re.split(r"^-- \[(\w+)\]\s*$", ler_sql(arquivo), flags=re.MULTILINE)
        # partes = [cabeçalho, nome1, texto1, nome2, texto2, ...]
        _consultas[arquivo] = {
            partes[i]: tirar_comentarios(partes[i + 1]).strip().rstrip(";")
            for i in range(1, len(partes), 2)
        }
    return _consultas[arquivo][nome]


def consultar(con, arquivo, nome, parametros=None):
    """Executa uma consulta pelo nome e devolve as linhas."""
    return con.execute(comando(arquivo, nome), parametros or {}).fetchall()


def executar(con, arquivo, nome, parametros=None):
    """Executa um comando que grava ou apaga (INSERT, DELETE) pelo nome."""
    con.execute(comando(arquivo, nome), parametros or {})


REVISTAS = "06_consultas_revistas.sql"
DOCENTE = "07_consultas_docente.sql"


# ---------------------------------------------------------------------
# Leitura dos CSVs do SJR
# ---------------------------------------------------------------------
# Colunas do CSV que usamos e o nome que elas recebem no banco
COLUNAS = {
    "Sourceid": "sourceid",
    "Title": "titulo",
    "Type": "tipo",
    "Issn": "issn",
    "SJR": "sjr",
    "SJR Best Quartile": "quartil",
    "H index": "h_index",
    "Country": "pais",
    "Publisher": "editora",
    "Categories": "categorias",
    "Areas": "areas",
}


def csvs_disponiveis():
    """Procura os arquivos 'scimagojr AAAA.csv' e devolve {ano: caminho}."""
    arquivos = {}
    for caminho in sorted(config.PASTA_DADOS.glob("*.csv")):
        achou = re.search(r"scimagojr\s*(\d{4})", caminho.name, re.IGNORECASE)
        if achou:
            arquivos[int(achou.group(1))] = caminho
    return arquivos


def uma_linha_por_item(dados, coluna):
    """Quebra uma coluna com vários itens separados por '; ' em várias linhas.
    'Hematology (Q1); Oncology (Q1)' vira duas linhas, uma para cada categoria."""
    tabela = dados[["sourceid", "ano"]].copy()
    tabela["texto"] = dados[coluna].fillna("").str.split("; ")
    return tabela.explode("texto")


def importar_ano(con, ano, caminho):
    """Lê o CSV de um ano e grava nas tabelas do banco."""
    tabela = pd.read_csv(caminho, sep=";", decimal=",", encoding="utf-8",
                         encoding_errors="replace")
    dados = tabela[list(COLUNAS)].rename(columns=COLUNAS)
    dados["ano"] = ano

    # Tabelas auxiliares (o equivalente ao dbWriteTable do R)
    dados.to_sql("sjr_bruto", con, if_exists="replace", index=False)
    uma_linha_por_item(dados, "categorias").to_sql("categoria_bruto", con, if_exists="replace", index=False)
    uma_linha_por_item(dados, "areas").to_sql("area_bruto", con, if_exists="replace", index=False)

    # O SQL passa os dados para as tabelas do SJR
    executar_arquivo(con, "03_importar_sjr.sql")
    for auxiliar in ("sjr_bruto", "categoria_bruto", "area_bruto"):
        con.execute(f"DROP TABLE {auxiliar}")

    calcular_percentil(con, ano)
    con.commit()


def calcular_percentil(con, ano):
    """Percentil de cada revista em cada categoria do ano (Tema_ME315):
        percentil = (nº de revistas da categoria com SJR <= ao da revista)
                    / (total de revistas da categoria)
    A melhor revista da categoria fica com percentil = 1."""
    linhas = consultar(con, REVISTAS, "categorias_do_ano", {"ano": ano})
    tabela = pd.DataFrame([dict(l) for l in linhas])
    if tabela.empty:
        return
    grupos = tabela.groupby("categoria")["sjr"]
    # rank "max": quantas revistas da categoria têm SJR menor ou igual
    tabela["posicao"] = grupos.rank(method="max").astype(int)
    tabela["n"] = grupos.transform("size").astype(int)
    tabela["percentil"] = tabela["posicao"] / tabela["n"]
    registros = tabela[["sourceid", "ano", "categoria", "quartil", "posicao", "n", "percentil"]]
    con.executemany(comando(REVISTAS, "gravar_percentil"),
                    [dict(zip(registros.columns, (v.item() if hasattr(v, "item") else v for v in linha)))
                     for linha in registros.itertuples(index=False)])


def anos_importados(con):
    return [linha["ano"] for linha in consultar(con, REVISTAS, "anos_importados")]


def preparar_banco():
    """Cria o banco (se preciso) e importa os anos de SJR que ainda faltam.
    Devolve a lista de anos disponíveis."""
    con = conectar()
    executar_arquivo(con, "01_criar_tabelas_sjr.sql")
    executar_arquivo(con, "02_criar_tabelas_docente.sql")
    executar_arquivo(con, "05_indices.sql")

    ja_importados = anos_importados(con)
    novos = {ano: caminho for ano, caminho in csvs_disponiveis().items()
             if ano not in ja_importados}

    if novos:
        print(f"Preparando o banco de dados ({len(novos)} ano(s) de SJR para importar).")
        print("Isso só acontece na primeira vez ou quando um CSV novo é colocado em dados/.")
        for ano, caminho in sorted(novos.items()):
            print(f"  importando SJR {ano}...", flush=True)
            importar_ano(con, ano, caminho)
        executar_arquivo(con, "04_atualizar_resumos.sql")
        print("Banco pronto.")

    anos = anos_importados(con)
    con.close()
    return anos


if __name__ == "__main__":
    # Permite montar o banco sem abrir o site: python banco.py
    print("Anos disponíveis:", preparar_banco())
