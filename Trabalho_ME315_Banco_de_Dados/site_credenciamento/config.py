"""
Configurações gerais do site de credenciamento docente.

Todos os caminhos são relativos à pasta deste arquivo, assim o projeto
funciona em qualquer computador (Windows, Mac ou Linux).
"""
import os
from pathlib import Path

# Senha geral da instituição (única senha pedida no login)
SENHA_GERAL = os.environ.get("SENHA_GERAL", "docentes-unicamp-2026")

# Pastas e arquivos
PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_DADOS = PASTA_PROJETO / "dados"          # onde ficam os CSVs do SJR
PASTA_SQL = PASTA_PROJETO / "sql"              # consultas SQL do projeto
ARQUIVO_BANCO = PASTA_PROJETO / "credenciamento.sqlite"

# Regras do credenciamento (Tema_ME315.pdf)
ANOS_PERIODO = 4           # quatro anos imediatamente anteriores à solicitação
MAX_ARTIGOS = 4            # até quatro artigos indicados
CORTE_PERCENTIL = 0.25     # só contam periódicos com p >= 0,25
PONTUACAO_MINIMA = 1.25    # soma mínima para o credenciamento
AMPLIACAO_PARENTAL_PCD = 2 # +50% de 4 anos = +2 anos (total de 6)

# Endereço local do site
PORTA = int(os.environ.get("PORT", 5050))
