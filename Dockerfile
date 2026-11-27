# Zarkhez AI API image for Cloud Run (Phase 10).
FROM node:20-bookworm-slim AS node
FROM python:3.11-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 HF_HOME=/app/.cache/huggingface NPM_CONFIG_CACHE=/root/.npm PORT=8080
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx && node --version && npm --version
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libglib2.0-0 ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
RUN npx -y -p open-meteo-mcp-server true ; npx -y @modelcontextprotocol/server-filesystem --help ; exit 0
RUN npx -y -p open-meteo-mcp-server open-meteo-mcp-server --help ; exit 0
COPY models/crop_leaf_diseases_vit_ft models/crop_leaf_diseases_vit_ft
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('wambugu71/crop_leaf_diseases_vit')"
COPY backend backend
COPY data/samples/forecast_chiniot.json data/samples/forecast_chiniot.json
RUN mkdir -p files farm_records
RUN python -c "from backend.tools import disease; disease.load_model(); print('labels', len(disease.model_labels()))"
EXPOSE 8080
CMD ["sh", "-c", "exec uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1 --proxy-headers --forwarded-allow-ips='*'"]
