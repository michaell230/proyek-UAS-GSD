FROM python:3.11-slim

RUN useradd -m -u 1000 user
WORKDIR /app

ENV HF_HOME=/app/.cache/huggingface \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY requirements-deploy.txt ./
RUN pip install --no-cache-dir -r requirements-deploy.txt

COPY --chown=user:user app/ ./app/
COPY --chown=user:user dataset/processed/ ./dataset/processed/
COPY --chown=user:user outputs/ ./outputs/
COPY --chown=user:user models/.gitkeep ./models/.gitkeep

RUN mkdir -p /app/.cache/huggingface /app/models && chown -R user:user /app

USER user

# Pre-build deterministic GNN weights and cache MiniLM embedding model at build time
RUN python app/export_artifacts.py

EXPOSE 7860

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
