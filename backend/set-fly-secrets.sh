#!/usr/bin/env bash
set -euo pipefail

if ! command -v flyctl >/dev/null 2>&1 && ! command -v fly >/dev/null 2>&1; then
  echo "Install Fly CLI first: curl -L https://fly.io/install.sh | sh"
  exit 1
fi

FLY="$(command -v flyctl || command -v fly)"
ROOT="$(cd "$(dirname "$0")" && pwd)"

if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
fi

: "${GEMINI_API_KEY:?Set GEMINI_API_KEY in backend/.env}"
: "${DATABASE_URL:?Set DATABASE_URL in backend/.env}"
: "${CORS_ORIGINS:?Set CORS_ORIGINS to your Vercel URL, e.g. https://your-app.vercel.app}"

"$FLY" secrets set \
  GEMINI_API_KEY="$GEMINI_API_KEY" \
  DATABASE_URL="$DATABASE_URL" \
  CORS_ORIGINS="$CORS_ORIGINS" \
  --app ai-email-campaign-optimizer-api

echo "Secrets set for ai-email-campaign-optimizer-api"
