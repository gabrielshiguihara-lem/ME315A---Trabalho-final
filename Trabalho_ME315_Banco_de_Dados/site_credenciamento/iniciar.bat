@echo off
REM Abre o site de credenciamento no Windows (dois cliques neste arquivo)
cd /d "%~dp0"

REM Procura o Python de verdade (o atalho da Microsoft Store nao serve)
set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY (
  echo.
  echo Python nao encontrado neste computador.
  echo 1. Baixe e instale em https://www.python.org/downloads/
  echo 2. Na primeira tela do instalador, marque "Add python.exe to PATH".
  echo 3. Depois abra este arquivo de novo.
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Primeira execucao: preparando o ambiente...
  %PY% -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo Nao foi possivel criar o ambiente do Python. Apague a pasta .venv e tente de novo.
  pause
  exit /b 1
)

echo Instalando as bibliotecas (so demora na primeira vez)...
".venv\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check -r requirements.txt
".venv\Scripts\python.exe" app.py
pause
