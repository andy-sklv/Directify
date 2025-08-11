#!/bin/sh
set -e
echo "Cron starting..."
while true; do
  echo "[cron] running renewals..."
  curl -s -X POST http://api:8000/api/billing/run-renewals -H "X-Cron-Token: ${CRON_INTERNAL_TOKEN}" || true
  # Cleanup expired test files
  curl -s http://api:8000/api/healthz >/dev/null 2>&1 || true
  sleep 86400
done
