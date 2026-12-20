#!/usr/bin/env bash
# Download a monthly uptime report as CSV.
# Docs: https://popwarmer.com/api (Monthly uptime reports)
#
# kind is summary (one row per monitor), daily (one row per monitor-day)
# or regions (one row per monitor and location). month defaults to the
# current UTC month; a future month is refused. Reports are available on
# every plan that includes PopChecker; API-key access follows the Pro and
# Enterprise rule for script access.
set -euo pipefail

: "${POPWARMER_API_KEY:?Set POPWARMER_API_KEY to a key from your account page}"
MONTH="${1:-$(date -u +%Y-%m)}"

curl -sS -H "Authorization: Bearer ${POPWARMER_API_KEY}" -O -J \
  "https://popwarmer.com/checker/report.csv?month=${MONTH}&kind=summary"

echo "Saved popchecker-report-${MONTH}.csv"
