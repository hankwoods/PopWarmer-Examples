#!/usr/bin/env bash
# Add a PopChecker monitor and list monitors as JSON.
# Docs: https://popwarmer.com/api (Add a monitor, Checker data)
#
# Monitor creation takes form fields. interval_minutes is one of 1, 5, 15
# or 30, limited by your tier: Free checks every 30 minutes, Pro as often
# as every 5, Enterprise as often as every minute. Creating a monitor
# past your cap is refused with an error naming the limit.
set -euo pipefail

: "${POPWARMER_API_KEY:?Set POPWARMER_API_KEY to a key from your account page}"

curl -sS -i -X POST https://popwarmer.com/checker/monitors \
  -H "Authorization: Bearer ${POPWARMER_API_KEY}" \
  --data-urlencode 'url=https://example.com/pricing' \
  --data-urlencode 'label=Pricing page' \
  --data-urlencode 'expected_status=200' \
  --data-urlencode 'interval_minutes=5'

echo
echo "Your monitors:"
curl -sS -H "Authorization: Bearer ${POPWARMER_API_KEY}" \
  https://popwarmer.com/checker/monitors
