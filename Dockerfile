FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
COPY LICENSE THIRD_PARTY_NOTICES.md /
RUN npm run build
FROM python:3.14-slim
LABEL org.opencontainers.image.title="VoiceBench AI" \
      org.opencontainers.image.description="Find where speech AI breaks." \
      org.opencontainers.image.authors="Divij Kulkarni" \
      org.opencontainers.image.source="https://github.com/divijkulkarni/Sarvam-Hackathon" \
      org.opencontainers.image.licenses="MIT"
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libsndfile1 && mkdir /data
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ backend/
COPY docs/v8-fixtures.json docs/v9-development.json docs/
COPY --from=web /web/dist frontend/dist/
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8765"]
