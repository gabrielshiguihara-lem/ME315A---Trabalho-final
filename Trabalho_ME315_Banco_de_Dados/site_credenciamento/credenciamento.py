"""
credenciamento.py - aplica as regras do Tema_ME315.

  Artigo X: soma dos p_i dos até 4 melhores artigos (p_i >= 0,25) >= 1,25
  Artigo Y: ampliação do período de análise
      1. parentalidade ........ +2 anos (50% de 4 -> total de 6)
      2. licença médica ....... + duração da licença (arredondada para cima, em anos)
      3. PcD .................. +2 anos (50% de 4 -> total de 6)
      Parentalidade e PcD não se somam entre si; a licença médica soma por cima.

O SQL (sql/07_consultas_docente.sql e sql/06_consultas_revistas.sql) só busca
e cruza os dados. As contas ficam aqui: p_i de cada artigo, escolha dos 4
melhores, soma, rankings e "onde publicar".
"""
import math

import config
from banco import DOCENTE, REVISTAS, consultar


def calcular_periodo(con, ano_solicitacao, pcd):
    """Define o período de análise e explica cada ampliação aplicada."""
    fim = ano_solicitacao - 1
    inicio_base = fim - config.ANOS_PERIODO + 1

    # Licenças que caem no período base: dias somados por tipo
    dias_por_tipo = {}
    for linha in consultar(con, DOCENTE, "licencas_no_periodo", {"inicio": inicio_base, "fim": fim}):
        dias_por_tipo[linha["tipo"]] = dias_por_tipo.get(linha["tipo"], 0) + (linha["dias"] or 0)

    ampliacao = 0
    motivos = []

    tem_parentalidade = "parentalidade" in dias_por_tipo
    if tem_parentalidade or pcd:
        ampliacao += config.AMPLIACAO_PARENTAL_PCD
        if tem_parentalidade and pcd:
            texto = "Licença-parentalidade e docente PcD (não se acumulam)"
        elif tem_parentalidade:
            texto = "Licença relacionada à parentalidade"
        else:
            texto = "Docente PcD ou com cônjuge/dependente que demanda cuidados"
        motivos.append((texto, config.AMPLIACAO_PARENTAL_PCD))

    if "medica" in dias_por_tipo:
        dias = dias_por_tipo["medica"]
        anos_medica = math.ceil(dias / 365)
        ampliacao += anos_medica
        motivos.append((f"Licença médica ({dias} dias, arredondado para cima)", anos_medica))

    inicio = inicio_base - ampliacao
    return {
        "ano_solicitacao": ano_solicitacao,
        "inicio_base": inicio_base,
        "inicio": inicio,
        "fim": fim,
        "anos": fim - inicio + 1,
        "ampliacao": ampliacao,
        "motivos": motivos,
    }


def calcular_resultado(con, periodo):
    """Calcula o p_i de cada artigo, escolhe os 4 melhores e soma."""
    inicio, fim = periodo["inicio"], periodo["fim"]
    artigos = {a["id"]: dict(a) for a in consultar(con, DOCENTE, "artigos")}
    no_periodo = [a for a in artigos.values() if a["ano"] is not None and inicio <= a["ano"] <= fim]

    # Linhas artigo x categoria x ano (vindas do SQL)
    linhas = consultar(con, DOCENTE, "percentis_dos_artigos", {"inicio": inicio, "fim": fim})
    por_artigo = {}
    for l in linhas:
        por_artigo.setdefault(l["artigo_id"], []).append(l)

    # p_i = MAIOR percentil da revista, em todas as categorias e anos do período
    pontuados = []
    origem = {}
    for artigo_id, lista in por_artigo.items():
        a = artigos[artigo_id]
        pi = max(l["percentil"] for l in lista)
        pontuados.append({
            "artigo_id": artigo_id,
            "titulo": a["titulo"],
            "ano": a["ano"],
            "issn": a["issn"],
            "revista": max(l["revista"] for l in lista),
            "pi": round(pi, 4),
            "pi_exato": pi,
            "escolhido": None,
        })
        # Categoria/ano em que a revista atingiu o p_i (fica o ano mais recente)
        melhor = sorted((l for l in lista if l["percentil"] == pi),
                        key=lambda l: (-l["ano"], l["categoria"]))[0]
        origem[artigo_id] = {
            "categoria": melhor["categoria"],
            "ano": melhor["ano"],
            "quartil": melhor["quartil"],
            "colocacao": melhor["n"] - melhor["posicao"] + 1,
            "n": melhor["n"],
        }

    # Ordem: maior p_i primeiro; no empate, o artigo mais recente
    pontuados.sort(key=lambda p: (-p["pi_exato"], -p["ano"], p["artigo_id"]))

    # Os até 4 melhores, só com p_i >= 0,25
    escolhidos = [p for p in pontuados if p["pi_exato"] >= config.CORTE_PERCENTIL][:config.MAX_ARTIGOS]
    for p in escolhidos:
        p["escolhido"] = p["artigo_id"]
    total = round(math.fsum(p["pi_exato"] for p in escolhidos), 4)

    # Artigos do período cuja revista não está no SJR nesses anos
    fora_sjr = sorted((a for a in no_periodo if a["id"] not in por_artigo),
                      key=lambda a: (-a["ano"], a["id"]))

    # Anos do período que não existem no banco de SJR
    anos_banco = consultar(con, REVISTAS, "anos_importados")
    anos_banco = [l["ano"] for l in anos_banco]
    anos_faltando = [ano for ano in range(inicio, fim + 1) if ano not in anos_banco]

    return {
        "artigos": pontuados,
        "origem": origem,
        "fora_sjr": fora_sjr,
        "qtd_escolhidos": len(escolhidos),
        "soma": total,
        "aprovado": total >= config.PONTUACAO_MINIMA,
        "falta": max(0, round(config.PONTUACAO_MINIMA - total, 4)),
        "total_artigos": len(artigos),
        "artigos_periodo": len(no_periodo),
        "anos_faltando": anos_faltando,
    }


def categorias_do_docente(con):
    """Categorias SJR das revistas em que o docente já publicou,
    da mais frequente para a menos frequente."""
    contagem = {}
    for l in consultar(con, DOCENTE, "categorias_dos_artigos"):
        contagem[l["categoria"]] = contagem.get(l["categoria"], 0) + 1
    lista = [{"categoria": c, "artigos": n} for c, n in contagem.items()]
    return sorted(lista, key=lambda c: (-c["artigos"], c["categoria"]))


# Ordenações da tela "Onde publicar": (nome na tela, chave de ordenação)
ORDENS = {
    "indice": ("Média − desvio", lambda v: (-v["indice"], -v["media"])),
    "media":  ("Média", lambda v: (-v["media"], v["desvio"])),
    "pior":   ("Pior ano", lambda v: (-v["pior"], -v["media"])),
    "q1":     ("Mais anos no Q1", lambda v: (-(v["anos_q1"] or 0), -v["media"])),
}


def onde_publicar(con, categoria, inicio, fim, ordem):
    """Revistas de uma categoria com a NOTA (média do percentil) e a
    CONSTÂNCIA (desvio-padrão do percentil) nos anos escolhidos."""
    # exige dados em pelo menos metade dos anos (mínimo 2)
    min_anos = max(2, math.ceil((fim - inicio + 1) / 2))

    por_revista = {}
    for l in consultar(con, REVISTAS, "percentis_da_categoria",
                       {"categoria": categoria, "inicio": inicio, "fim": fim}):
        por_revista.setdefault(l["sourceid"], []).append(l)

    revistas = []
    for sourceid, lista in por_revista.items():
        if len(lista) < min_anos:
            continue
        valores = [l["percentil"] for l in lista]
        media = math.fsum(valores) / len(valores)
        # desvio-padrão: raiz de (média de x² - média de x ao quadrado)
        variancia = math.fsum(v * v for v in valores) / len(valores) - media * media
        desvio = math.sqrt(abs(variancia))
        anos_q1 = sum(1 for l in lista if l["quartil"] == "Q1")
        revistas.append({
            "sourceid": sourceid,
            "titulo": lista[0]["titulo"],
            "pais": lista[0]["pais"],
            "anos": len(lista),
            "media": round(media, 4),
            "desvio": round(desvio, 4),
            "pior": round(min(valores), 4),
            "melhor": round(max(valores), 4),
            "anos_q1": anos_q1 or None,
            "indice": round(media - desvio, 4),
        })

    chave = ORDENS.get(ordem, ORDENS["indice"])[1]
    revistas.sort(key=lambda v: chave(v) + (v["titulo"],))
    return revistas[:40]


def ranking(con, ano, area, categoria, busca, limite=100):
    """Ranking das revistas de um ano: por categoria (pelo percentil),
    por grande área ou geral (pelo SJR, com o melhor percentil da revista)."""
    parametros = {"ano": ano, "area": area, "categoria": categoria, "busca": f"%{busca}%"}

    if categoria:
        revistas = []
        for l in consultar(con, REVISTAS, "revistas_da_categoria", parametros)[:limite]:
            v = dict(l)
            v["percentil"] = round(v["percentil"], 4)
            v["colocacao"] = v["n"] - v["posicao"] + 1
            revistas.append(v)
        return revistas

    nome = "revistas_da_area" if area else "revistas_do_ano"
    melhores = {}
    for l in consultar(con, REVISTAS, nome, parametros):
        atual = melhores.get(l["sourceid"])
        if atual is None or l["percentil"] > atual["percentil"]:
            melhores[l["sourceid"]] = dict(l)
    revistas = sorted(melhores.values(), key=lambda v: (-(v["sjr"] or 0), v["titulo"]))[:limite]
    for v in revistas:
        v["percentil"] = round(v["percentil"], 4)
    return revistas
