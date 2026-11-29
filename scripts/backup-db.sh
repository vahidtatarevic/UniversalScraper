#!/usr/bin/env bash
# Dump the Postgres database and upload it to S3.
set -euo pipefail

cd "$(dirname "$0")/.."
BUCKET="$(grep -E '^BACKUP_BUCKET=' .env | cut -d= -f2-)"
: "${BUCKET:?BACKUP_BUCKET is not set in .env}"

STAMP="$(date -u +%Y-%m-%dT%H-%M-%SZ)"
FILE="/tmp/universescrape-${STAMP}.dump"

docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$FILE"
aws s3 cp "$FILE" "s3://${BUCKET}/db/$(basename "$FILE")" --only-show-errors
rm -f "$FILE"
echo "Backup uploaded: $(basename "$FILE")"