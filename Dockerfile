# ── Imagem base ──────────────────────────────────────────────────
FROM python:3.11-slim

# ── Variáveis de ambiente do Python ──────────────────────────────
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ── Diretório de trabalho ─────────────────────────────────────────
WORKDIR /app

# ── Copia e instala dependências primeiro (cache do Docker) ───────
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copia o restante da aplicação ────────────────────────────────
COPY app/ .

# ── Expõe a porta do Flask ────────────────────────────────────────
EXPOSE 5000

# ── Comando de inicialização ──────────────────────────────────────
CMD ["python", "app.py"]
