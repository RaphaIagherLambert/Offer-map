# Build frontend
FROM node:22-alpine AS frontend
WORKDIR /build
COPY preview-web/package.json preview-web/package-lock.json ./
RUN npm ci
COPY preview-web/ ./
RUN npm run build

# Run API + static UI
FROM python:3.12-slim
WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV OFFER_MAP_HOST=0.0.0.0
ENV OFFER_MAP_OPEN_ACCESS=true
ENV OFFER_MAP_DISCOVERY_MODE=demo

COPY pyproject.toml requirements.txt ./
COPY offer_map/ offer_map/
RUN pip install --no-cache-dir -e .

COPY --from=frontend /build/dist preview-web/dist

EXPOSE 8080
CMD ["python", "-m", "offer_map.serve"]
