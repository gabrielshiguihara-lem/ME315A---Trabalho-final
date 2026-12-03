"""
lattes.py - lê o currículo Lattes (XML ou ZIP) e grava no banco.

O Lattes exporta o currículo como um arquivo .xml ou como um .zip que
contém o .xml (curriculo.xml). Aqui só lemos o arquivo e gravamos:
  - o docente (nome, identificador, se é PcD)
  - os artigos publicados em periódicos (título, ano, revista, ISSN)
  - as licenças (parentalidade, médica)
"""
import io
import zipfile
import xml.etree.ElementTree as ET
from datetime import date

from banco import DOCENTE, executar


class ErroLattes(Exception):
    """Erro com mensagem amigável para mostrar na tela."""


def abrir_xml(conteudo, nome_arquivo):
    """Recebe os bytes do arquivo enviado e devolve a raiz do XML."""
    nome = nome_arquivo.lower()

    if nome.endswith(".zip") or conteudo[:2] == b"PK":
        try:
            pacote = zipfile.ZipFile(io.BytesIO(conteudo))
        except zipfile.BadZipFile:
            raise ErroLattes("O arquivo .zip está corrompido.")
        xmls = [n for n in pacote.namelist() if n.lower().endswith(".xml")]
        if not xmls:
            raise ErroLattes("O .zip não contém nenhum arquivo .xml do Lattes.")
        conteudo = pacote.read(xmls[0])

    try:
        raiz = ET.fromstring(conteudo)
    except ET.ParseError:
        raise ErroLattes("Não foi possível ler o arquivo. Envie o XML (ou ZIP) exportado do Lattes.")

    if raiz.tag != "CURRICULO-VITAE":
        raise ErroLattes("O arquivo não parece ser um currículo Lattes.")
    return raiz


def converter_data(texto):
    """'04062023' (DDMMAAAA) -> date(2023, 6, 4). Devolve None se inválida."""
    try:
        return date(int(texto[4:8]), int(texto[2:4]), int(texto[0:2]))
    except (TypeError, ValueError):
        return None


def classificar_licenca(tipo):
    """Agrupa o tipo de licença do Lattes nas categorias do Artigo Y."""
    tipo = (tipo or "").upper()
    if any(p in tipo for p in ["PATERN", "MATERN", "PARENT", "ADOC", "ADOÇ"]):
        return "parentalidade"
    if any(p in tipo for p in ["MEDIC", "MÉDIC", "SAUDE", "SAÚDE", "DOENC", "DOENÇ", "TRATAMENTO"]):
        return "medica"
    return "outra"


def extrair(raiz):
    """Tira do XML apenas o que o site precisa."""
    gerais = raiz.find("DADOS-GERAIS")
    pcd = (gerais.get("PCD") or "").strip().upper() in ("SIM", "S", "TRUE", "1")

    docente = {
        "nome": gerais.get("NOME-COMPLETO", ""),
        "id_lattes": raiz.get("NUMERO-IDENTIFICADOR", ""),
        "atualizacao": raiz.get("DATA-ATUALIZACAO", ""),
        "pcd_xml": 1 if pcd else 0,
    }

    artigos = []
    for artigo in raiz.iter("ARTIGO-PUBLICADO"):
        basicos = artigo.find("DADOS-BASICOS-DO-ARTIGO")
        detalhe = artigo.find("DETALHAMENTO-DO-ARTIGO")
        if basicos is None or detalhe is None:
            continue
        ano = basicos.get("ANO-DO-ARTIGO", "")
        artigos.append({
            "titulo": basicos.get("TITULO-DO-ARTIGO", "").strip(),
            "ano": int(ano) if ano.isdigit() else None,
            "revista": detalhe.get("TITULO-DO-PERIODICO-OU-REVISTA", "").strip(),
            # mesmo formato do SJR: 8 caracteres, sem hífen, X maiúsculo
            "issn": detalhe.get("ISSN", "").replace("-", "").strip().upper(),
            "doi": basicos.get("DOI", ""),
        })

    licencas = []
    for licenca in gerais.iter("LICENCA"):
        inicio = converter_data(licenca.get("DATA-INICIO-LICENCA"))
        fim = converter_data(licenca.get("DATA-FIM-LICENCA"))
        if inicio is None or fim is None:
            continue
        licencas.append(montar_licenca(licenca.get("TIPO-LICENCA", ""), inicio, fim, "lattes"))

    return docente, artigos, licencas


def montar_licenca(descricao, inicio, fim, origem):
    """Monta o dicionário de uma licença (usado pelo XML e pelo formulário)."""
    if fim < inicio:
        inicio, fim = fim, inicio
    return {
        "tipo": classificar_licenca(descricao),
        "descricao": descricao,
        "inicio": inicio.isoformat(),
        "fim": fim.isoformat(),
        "ano_inicio": inicio.year,
        "ano_fim": fim.year,
        "dias": (fim - inicio).days + 1,
        "origem": origem,
    }


def gravar_licenca(con, licenca):
    executar(con, DOCENTE, "gravar_licenca", licenca)


def gravar(con, docente, artigos, licencas):
    """Apaga o currículo anterior e grava o novo."""
    executar(con, DOCENTE, "apagar_docente")
    executar(con, DOCENTE, "apagar_artigos")
    executar(con, DOCENTE, "apagar_licencas")

    executar(con, DOCENTE, "gravar_docente", docente)
    for artigo in artigos:
        executar(con, DOCENTE, "gravar_artigo", artigo)
    for licenca in licencas:
        gravar_licenca(con, licenca)
    con.commit()


def importar(con, conteudo, nome_arquivo):
    """Função chamada pelo site: lê o arquivo e grava tudo no banco."""
    raiz = abrir_xml(conteudo, nome_arquivo)
    docente, artigos, licencas = extrair(raiz)
    if not artigos:
        raise ErroLattes("Nenhum artigo publicado em periódico foi encontrado no currículo.")
    gravar(con, docente, artigos, licencas)
    return docente, artigos, licencas
