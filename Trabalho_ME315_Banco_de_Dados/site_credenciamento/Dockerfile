# Imagem para publicar o site na internet (Hugging Face Spaces ou Render).
# O banco credenciamento.sqlite é montado durante o build, a partir dos CSVs de dados/,
# assim o site já abre pronto.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PORT=7860

RUN useradd -m -u 1000 usuario && mkdir /app && chown usuario /app
WORKDIR /app

COPY requirements-servidor.txt .
RUN pip install --no-cache-dir -r requirements-servidor.txt

COPY --chown=usuario . .
USER usuario

# Os CSVs do SJR vão compactados (.csv.gz) para caber no GitHub; aqui são descompactados
# e o banco SQLite é montado (SQL da pasta sql/)
RUN if ls dados/*.csv.gz >/dev/null 2>&1; then gunzip -f dados/*.csv.gz; fi && python banco.py

EXPOSE 7860
# Um único processo (a sessão de login fica na memória dele), com várias threads
CMD ["sh", "-c", "gunicorn --workers 1 --threads 4 --timeout 180 --bind 0.0.0.0:${PORT} app:app"]
