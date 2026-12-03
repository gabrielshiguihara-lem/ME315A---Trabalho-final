"""
app.py - site de credenciamento docente (ME315).

Para abrir: python app.py   (ou dois cliques em iniciar.bat / iniciar.sh)
O navegador abre sozinho em http://127.0.0.1:5050
"""
import os
import threading
import webbrowser
from datetime import date
from functools import wraps

from flask import Flask, redirect, render_template, request, session, url_for, flash

import config
import lattes
from banco import DOCENTE, REVISTAS, conectar, consultar, executar, preparar_banco, anos_importados
from credenciamento import (ORDENS, calcular_periodo, calcular_resultado, categorias_do_docente,
                            onde_publicar, ranking as montar_ranking)

app = Flask(__name__)
app.secret_key = os.urandom(24)                       # nova chave a cada vez que o site abre
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024   # arquivos de até 20 MB


# ---------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------
def anos_sjr():
    con = conectar()
    anos = anos_importados(con)
    con.close()
    return anos


def docente_atual(con):
    linhas = consultar(con, DOCENTE, "dados_docente")
    return linhas[0] if linhas else None


def login_obrigatorio(funcao):
    """Só deixa abrir a página quem digitou a senha geral."""
    @wraps(funcao)
    def verificar(*args, **kwargs):
        if not session.get("logado"):
            return redirect(url_for("entrada"))
        return funcao(*args, **kwargs)
    return verificar


@app.template_filter("br")
def numero_br(valor, casas=3):
    """0.8914 -> '0,891' (vírgula decimal)."""
    if valor is None:
        return "—"
    return f"{valor:.{casas}f}".replace(".", ",")


@app.template_filter("data")
def data_br(texto):
    """'2023-06-04' -> '04/06/2023'"""
    if not texto:
        return "—"
    ano, mes, dia = texto.split("-")
    return f"{dia}/{mes}/{ano}"


@app.template_filter("data_lattes")
def data_lattes(texto):
    """'26102026' -> '26/10/2026'"""
    if not texto or len(texto) != 8:
        return "—"
    return f"{texto[0:2]}/{texto[2:4]}/{texto[4:8]}"


NOMES_LICENCA = {
    "parentalidade": "Parentalidade",
    "medica": "Médica",
    "outra": "Outra (não amplia o período)",
}


@app.context_processor
def variaveis_gerais():
    return {
        "config": config,
        "nomes_licenca": NOMES_LICENCA,
        "pagina": request.endpoint,
    }


# ---------------------------------------------------------------------
# Entrada (login com a senha geral)
# ---------------------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def entrada():
    if session.get("logado"):
        return redirect(url_for("enviar_lattes"))

    erro = None
    if request.method == "POST":
        if request.form.get("senha", "") == config.SENHA_GERAL:
            session["logado"] = True
            return redirect(url_for("enviar_lattes"))
        erro = "Senha incorreta. Use a senha geral fornecida pela instituição."
    return render_template("entrada.html", erro=erro, anos=anos_sjr())


@app.route("/sair")
def sair():
    session.clear()
    return redirect(url_for("entrada"))


# ---------------------------------------------------------------------
# Passo 1: envio do Lattes
# ---------------------------------------------------------------------
@app.route("/lattes", methods=["GET", "POST"])
@login_obrigatorio
def enviar_lattes():
    con = conectar()
    erro = None

    if request.method == "POST":
        arquivo = request.files.get("arquivo")
        if not arquivo or arquivo.filename == "":
            erro = "Escolha o arquivo XML ou ZIP exportado do Lattes."
        else:
            try:
                docente, artigos, licencas = lattes.importar(con, arquivo.read(), arquivo.filename)
                session["pcd"] = bool(docente["pcd_xml"])
                session.pop("ano_solicitacao", None)
                flash(f"Currículo de {docente['nome']} lido: {len(artigos)} artigos "
                      f"e {len(licencas)} licença(s) encontradas.")
                con.close()
                return redirect(url_for("situacoes"))
            except lattes.ErroLattes as e:
                erro = str(e)

    docente = docente_atual(con)
    con.close()
    return render_template("lattes.html", erro=erro, docente=docente)


# ---------------------------------------------------------------------
# Passo 2: situações especiais (licenças, PcD, ano da solicitação)
# ---------------------------------------------------------------------
@app.route("/situacoes", methods=["GET", "POST"])
@login_obrigatorio
def situacoes():
    con = conectar()
    docente = docente_atual(con)
    if docente is None:
        con.close()
        return redirect(url_for("enviar_lattes"))

    anos = anos_importados(con)
    opcoes_ano = sorted({a + 1 for a in anos}, reverse=True)

    if request.method == "POST":
        session["pcd"] = request.form.get("pcd") == "sim"
        session["ano_solicitacao"] = int(request.form.get("ano_solicitacao", opcoes_ano[0]))
        con.close()
        return redirect(url_for("resultado"))

    licencas = consultar(con, DOCENTE, "lista_licencas")
    con.close()
    return render_template(
        "situacoes.html",
        docente=docente,
        licencas=licencas,
        opcoes_ano=opcoes_ano,
        ano_escolhido=session.get("ano_solicitacao", opcoes_ano[0]),
        pcd=session.get("pcd", False),
    )


@app.route("/licenca/adicionar", methods=["POST"])
@login_obrigatorio
def adicionar_licenca():
    try:
        inicio = date.fromisoformat(request.form["inicio"])
        fim = date.fromisoformat(request.form["fim"])
    except (KeyError, ValueError):
        flash("Informe as datas de início e de fim da licença.", "erro")
        return redirect(url_for("situacoes"))

    descricao = "LICENCA MEDICA" if request.form.get("tipo") == "medica" else "LICENCA PARENTALIDADE"
    con = conectar()
    lattes.gravar_licenca(con, lattes.montar_licenca(descricao, inicio, fim, "manual"))
    con.commit()
    con.close()
    return redirect(url_for("situacoes"))


@app.route("/licenca/<int:id_licenca>/remover", methods=["POST"])
@login_obrigatorio
def remover_licenca(id_licenca):
    con = conectar()
    executar(con, DOCENTE, "remover_licenca", {"id": id_licenca})
    con.commit()
    con.close()
    return redirect(url_for("situacoes"))


# ---------------------------------------------------------------------
# Passo 3: resultado e relatório
# ---------------------------------------------------------------------
def montar_resultado():
    con = conectar()
    docente = docente_atual(con)
    if docente is None:
        con.close()
        return None
    anos = anos_importados(con)
    ano_solicitacao = session.get("ano_solicitacao", max(anos) + 1)
    periodo = calcular_periodo(con, ano_solicitacao, session.get("pcd", False))
    resultado = calcular_resultado(con, periodo)
    con.close()
    return {"docente": docente, "periodo": periodo, "r": resultado,
            "pcd": session.get("pcd", False), "hoje": date.today().strftime("%d/%m/%Y")}


@app.route("/resultado")
@login_obrigatorio
def resultado():
    dados = montar_resultado()
    if dados is None:
        return redirect(url_for("enviar_lattes"))
    return render_template("resultado.html", **dados)


@app.route("/relatorio")
@login_obrigatorio
def relatorio():
    dados = montar_resultado()
    if dados is None:
        return redirect(url_for("enviar_lattes"))
    return render_template("relatorio.html", **dados)


# ---------------------------------------------------------------------
# Onde publicar: nota e constância das revistas na área do docente
# ---------------------------------------------------------------------
@app.route("/onde-publicar")
@login_obrigatorio
def tela_onde_publicar():
    con = conectar()
    anos = anos_importados(con)
    docente = docente_atual(con)

    categorias_docente = categorias_do_docente(con) if docente else []
    todas = [l["categoria"] for l in consultar(con, REVISTAS, "todas_categorias")]

    padrao = categorias_docente[0]["categoria"] if categorias_docente else "Statistics and Probability"
    categoria = request.args.get("categoria") or padrao
    if categoria not in todas:
        categoria = padrao

    janelas = sorted({min(3, len(anos)), min(5, len(anos)), len(anos)})
    janela = request.args.get("janela", type=int) or min(5, len(anos))
    if janela not in janelas:
        janela = janelas[-1]
    fim = max(anos)
    inicio = fim - janela + 1

    ordem = request.args.get("ordem", "indice")
    if ordem not in ORDENS:
        ordem = "indice"

    revistas = onde_publicar(con, categoria, inicio, fim, ordem)
    minhas = {l["sourceid"] for l in consultar(con, DOCENTE, "revistas_do_docente")} if docente else set()
    con.close()

    return render_template(
        "onde_publicar.html",
        docente=docente, categorias_docente=categorias_docente[:8], todas=todas,
        categoria=categoria, janela=janela, janelas=janelas, inicio=inicio, fim=fim,
        ordem=ordem, ordens=ORDENS, revistas=revistas, minhas=minhas,
    )


# ---------------------------------------------------------------------
# Ranking de revistas por área / categoria
# ---------------------------------------------------------------------
@app.route("/ranking")
@login_obrigatorio
def ranking():
    con = conectar()
    anos = anos_importados(con)
    ano = request.args.get("ano", type=int) or max(anos)
    if ano not in anos:
        ano = max(anos)

    areas = [l["area"] for l in consultar(con, REVISTAS, "areas", {"ano": ano})]
    area = request.args.get("area", "")
    if area not in areas:
        area = ""

    if area:
        categorias = [l["categoria"] for l in consultar(con, REVISTAS, "categorias_da_area", {"ano": ano, "area": area})]
    else:
        categorias = [l["categoria"] for l in consultar(con, REVISTAS, "todas_categorias")]
    categoria = request.args.get("categoria", "")
    if categoria not in categorias:
        categoria = ""

    texto = request.args.get("busca", "").strip()
    revistas = montar_ranking(con, ano, area, categoria, texto)
    con.close()

    return render_template(
        "ranking.html", anos=sorted(anos, reverse=True), ano=ano, areas=areas, area=area,
        categorias=categorias, categoria=categoria, busca=texto, revistas=revistas,
    )


@app.errorhandler(413)
def arquivo_grande(_erro):
    flash("O arquivo é grande demais (limite de 20 MB).", "erro")
    return redirect(url_for("enviar_lattes"))


# ---------------------------------------------------------------------
# Início do programa
# ---------------------------------------------------------------------
if __name__ == "__main__":
    anos = preparar_banco()
    if not anos:
        print("\nNenhum arquivo do SJR encontrado.")
        print(f"Coloque os arquivos 'scimagojr AAAA.csv' na pasta: {config.PASTA_DADOS}")
        input("Pressione Enter para sair...")
        raise SystemExit(1)

    endereco = f"http://127.0.0.1:{config.PORTA}"
    print(f"\nSite disponível em {endereco}  (feche esta janela para encerrar)")
    threading.Timer(1.5, lambda: webbrowser.open(endereco)).start()
    app.run(host="127.0.0.1", port=config.PORTA, debug=False)
