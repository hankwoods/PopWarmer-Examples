#!/usr/bin/env python3
"""Warm a list of URLs after a deploy, using the PopWarmer API.

Two steps, as documented at https://popwarmer.com/api:
1. POST /api/job with {"urls": [...]} mints one job per URL and returns
   a short-lived token plus the location endpoints for your tier.
2. For each job, call every location's /warm endpoint with the target URL
   and the token, staggered in batches of five locations with about
   600 ms between batch starts, so warming never arrives as a burst.

Paced jobs (asset and sitemap runs) carry delay_ms: wait for the delay
before calling that job's locations, because the token is not valid
before its window opens.

Usage:
    export POPWARMER_API_KEY="pwk_YOUR_KEY"
    python3 warm_after_deploy.py https://example.com/ https://example.com/pricing

Requires a Warmer Pro or Enterprise plan (or Pro+ / Enterprise+).
Standard library only.
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request

BASE = "https://popwarmer.com"
BATCH_SIZE = 5
BATCH_GAP_S = 0.6


def post_job(api_key, urls):
    body = json.dumps({"urls": urls}).encode()
    req = urllib.request.Request(
        f"{BASE}/api/job",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def call_location(host, target, token):
    query = urllib.parse.urlencode({"url": target, "t": token})
    url = f"https://{host}/warm?{query}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return json.load(resp)
    except Exception as exc:  # one location failing is not a failed job
        return {"ok": False, "error": str(exc)}


def run_job(job):
    """Fan one minted job out to its locations, staggered."""
    delay_ms = job.get("delay_ms", 0)
    if delay_ms:
        time.sleep(delay_ms / 1000)
    variants = job.get("variants", [])
    results = []
    for start in range(0, len(variants), BATCH_SIZE):
        if start:
            time.sleep(BATCH_GAP_S)
        for variant in variants[start : start + BATCH_SIZE]:
            results.append(
                (variant, call_location(variant["host"], job["target"], job["token"]))
            )
    return results


def main():
    api_key = os.environ.get("POPWARMER_API_KEY")
    if not api_key:
        sys.exit("Set POPWARMER_API_KEY to a key from your PopWarmer account page.")
    urls = sys.argv[1:]
    if not urls:
        sys.exit("Pass at least one URL to warm.")
    if len(urls) > 100:
        sys.exit("The batch form takes at most 100 URLs per call.")

    answer = post_job(api_key, urls)
    if answer.get("skipped_quota"):
        print(f"Note: {answer['skipped_quota']} URL(s) skipped, monthly quota reached.")

    for job in answer.get("results", []):
        target = job.get("target", "?")
        if "error" in job:
            extra = ""
            if job["error"] == "cooldown":
                extra = f" (retry in {job.get('retry_after_s', '?')}s)"
            print(f"{target}: skipped, {job['error']}{extra}")
            continue
        results = run_job(job)
        confirmed = sum(1 for _, r in results if r.get("confirmed_warm"))
        served = sum(1 for _, r in results if r.get("ok"))
        print(
            f"{target}: tier {job.get('tier')}, "
            f"{confirmed}/{len(results)} locations confirmed a cache HIT, "
            f"{served}/{len(results)} served OK"
        )
        for variant, result in results:
            if not result.get("ok"):
                print(f"  {variant.get('region')}: failed ({result.get('error', result.get('status'))})")


if __name__ == "__main__":
    main()
