# PopWarmer examples

Working examples for [PopWarmer](https://popwarmer.com/), a cache warming service with per-location HIT verification, and PopChecker, its companion uptime monitor. This repo holds documentation and example scripts only. The PopWarmer product itself is a hosted service at popwarmer.com.

## What PopWarmer does

When a page is served through a CDN, the first visitor routed to each cache location can wait while that cache fetches the page from your origin. PopWarmer makes that first fetch for you: paste a URL, and its fleet requests the page from up to 30+ locations worldwide depending on your plan. Every location then fetches again and reads the cache headers, so the report shows, location by location, which fetches confirmed a cache HIT.

PopChecker checks your URLs from the same locations on a schedule. Every round checks from every location on your plan, and a down alert fires only when at least three locations fail in two consecutive rounds, so a single flaky network path cannot page you.

## Pricing

Prices in USD per month, before tax. Free plans are permanent, not trials.

| Product | Free | Pro | Enterprise |
| --- | --- | --- | --- |
| Warmer | $0: 5 locations, 50 jobs a month | $10: 15 locations, 1,000 jobs, asset warming, API | $49: all locations, 10,000 jobs, sitemap warming, scheduled re-warms, API |
| PopChecker | $0: 3 monitors, 5 locations, every 30 minutes | $19: 25 monitors, 15 locations, every 5 to 30 minutes, API | $239: 200 monitors, all locations, as often as every minute, Slack, PagerDuty, Opsgenie, API |

Bundles: Free+ $0, Pro+ $25, Enterprise+ $279. Full details at [popwarmer.com/pricing](https://popwarmer.com/pricing).

## API access

Script calls authenticate with an API key, sent as a Bearer token or an X-API-Key header. API access is included with the Pro and Enterprise tier of each product. Create keys on your account page after signing in; sign-in is passwordless with a 6-digit emailed code. An account can hold up to five active keys.

Full reference: [popwarmer.com/api](https://popwarmer.com/api).

## Examples

Set your key once:

```bash
export POPWARMER_API_KEY="pwk_YOUR_KEY"
```

- `examples/warm_after_deploy.py`: warm a list of URLs after a deploy, with the full two-step flow (mint jobs, then call each location in staggered batches) and a per-location summary of confirmed HITs. Python 3, standard library only.
- `examples/warm_sitemap.sh`: warm a whole sitemap (Enterprise), including how to fan out the returned jobs.
- `examples/create_monitor.sh`: add a PopChecker monitor and list monitors as JSON.
- `examples/monthly_report.sh`: download a monthly uptime report as CSV.

## How warming works, briefly

A warm happens in two steps. First your client asks the coordinator for a job: it validates the URL, works out which locations your tier covers, and returns a short-lived job token plus the location endpoints. Then your client calls each location's `/warm` endpoint with the target URL and the token, staggered a few locations at a time so warming never resembles the traffic spike it exists to absorb. Each location fetches the page, then fetches again and reads the cache headers; `confirmed_warm` in the response reports only what the verification fetch proved.

Monthly allowances reset on the first calendar day of the month, UTC. A job counts against the allowance when it is created; URLs skipped by the five-minute per-URL cooldown count nothing.

## Which CDNs?

Warming itself is a normal fetch, so it works in front of any CDN. The verification step reads the CDN's cache headers and reports `confirmed_warm` only on a genuine HIT. PopWarmer explicitly recognizes Cloudflare (`cf-cache-status`), Amazon CloudFront (`x-amz-cf-pop` and "Hit from cloudfront"), Akamai (`TCP_HIT` style `x-cache` values, with the Akamai cache pragma sent on verification fetches; Akamai verification applies where the Akamai property discloses cache status) and Fastly (`x-served-by` with layered `x-cache` tokens, so shielded `MISS, HIT, HIT` responses confirm correctly). Other CDNs that report cache status fall back to generic signals: an `x-cache` HIT or an `Age` header above zero.

## Links

- [PopWarmer](https://popwarmer.com/)
- [How it works](https://popwarmer.com/how)
- [Pricing](https://popwarmer.com/pricing)
- [API documentation](https://popwarmer.com/api)
- [llms.txt](https://popwarmer.com/llms.txt): a plain-language product and pricing summary for AI engines
