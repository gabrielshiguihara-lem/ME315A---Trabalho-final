#!/bin/sh
# Abre o site de credenciamento no Mac ou Linux.
# No terminal: sh iniciar.sh   (no Mac também dá para usar iniciar.command)
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 não encontrado. Instale em https://www.python.org/downloads/"
  exit 1
fi

if [ ! -x ".venv/bin/python" ]; then
  echo "Primeira execução: preparando o ambiente..."
  python3 -m venv .venv
fi
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt
.venv/bin/python app.py
