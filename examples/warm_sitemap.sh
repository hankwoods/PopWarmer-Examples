#!/usr/bin/env bash
# Warm a whole sitemap (Warmer Enterprise).
# Docs: https://popwarmer.com/api (Warm a whole sitemap)
#
# The coordinator fetches the sitemap itself, follows indexes two levels
# deep across at most ten documents, extracts up to 500 page URLs, and
# mints a job for each, at most 100 per call. A sitemap run counts as one
# job for every 15 URLs warmed and can use at most a tenth of your
# monthly allowance. Jobs are paced in batches of five URLs three seconds
# apart; each carries delay_ms, and its token is valid only once that
# delay has passed. Fan each job out with warm_after_deploy.py's run_job
# logic, or the web UI, once its window opens.
set -euo pipefail

: "${POPWARMER_API_KEY:?Set POPWARMER_API_KEY to a key from your account page}"

curl -sS -X POST https://popwarmer.com/api/job/sitemap \
  -H "Authorization: Bearer ${POPWARMER_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"sitemap": "https://example.com/sitemap.xml"}'
