#!/usr/bin/env bash
set -euo pipefail

if ! command -v docker >/dev/null; then
  sudo apt-get update
  sudo apt-get install -y docker.io docker-compose-plugin
  sudo usermod -aG docker "$USER" || true
fi

if [ ! -f .env ]; then
  cp .env.example .env
  echo ">> Please edit .env with real domains and YooKassa keys"
fi

docker compose build
docker compose up -d

# Apply migrations
docker compose cp api/app/migrations.sql postgres:/docker-entrypoint-initdb.d/migrations.sql
docker compose exec -T postgres psql -U "${POSTGRES_USER:-directify}" -d "${POSTGRES_DB:-directify}" -f /docker-entrypoint-initdb.d/migrations.sql

echo ">> Done. Open https://${PUBLIC_LANDING_DOMAIN:-localhost} and https://${PUBLIC_APP_DOMAIN:-localhost}"
