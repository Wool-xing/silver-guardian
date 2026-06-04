#!/bin/bash
# Database backup script — run via cron daily
# Usage: ./backup.sh
# Cron: 0 2 * * * /path/to/backup.sh

set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
PG_USER="${POSTGRES_USER:-postgres}"
PG_PASSWORD="${POSTGRES_PASSWORD:-}"
PG_HOST="${PG_HOST:-localhost}"
PG_PORT="${PG_PORT:-5432}"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
mkdir -p "$BACKUP_DIR"

export PGPASSWORD="$PG_PASSWORD"

DATABASES=("subsai" "virtue" "pettrust" "silver_guardian" "smb_ai_os")

for DB in "${DATABASES[@]}"; do
    FILE="$BACKUP_DIR/${DB}_${TIMESTAMP}.sql.gz"
    pg_dump -h "$PG_HOST" -p "$PG_PORT" -U "$PG_USER" -d "$DB" \
        --no-owner --no-acl | gzip > "$FILE"
    echo "[$(date)] Backed up $DB → $FILE ($(du -h "$FILE" | cut -f1))"
done

# Cleanup old backups
find "$BACKUP_DIR" -name "*.sql.gz" -mtime +"$RETENTION_DAYS" -delete
echo "[$(date)] Cleaned backups older than ${RETENTION_DAYS} days"

unset PGPASSWORD
