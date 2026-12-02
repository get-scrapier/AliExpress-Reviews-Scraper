[![AliExpress Reviews Scraper API by Scrapier](assets/banner.svg)](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper)

# AliExpress Reviews Scraper for Python

Scrape the reviews on an AliExpress product to JSON, with ratings, buyer photos, variants and seller responses. Built on the [Scrapier API](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper):
one HTTPS request, no headless browser to run, no parser to maintain.

[![tests](https://github.com/get-scrapier/AliExpress-Reviews-Scraper/actions/workflows/test.yml/badge.svg)](https://github.com/get-scrapier/AliExpress-Reviews-Scraper/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](pyproject.toml)
[![Get a free API key](https://img.shields.io/badge/Get_a_free_API_key-F4511E)](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper)

[Quickstart](#quickstart) · [Fields](#what-it-does) · [CLI](#command-line) · [FAQ](#faq)

## Quickstart

1. Get an API key from the [Scrapier dashboard](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper). No credit card needed to start.
2. Install:

   ```bash
   pip install git+https://github.com/get-scrapier/AliExpress-Reviews-Scraper
   ```

3. Run:

```python
from scrapier_aliexpress_reviews import AliExpressReviews

client = AliExpressReviews(api_key="sk_live_...")   # or set SCRAPIER_API_KEY

reviews = client.reviews(product_id,
                         review_filter="image",
                         max_items=100)
for review in reviews:
    print(review["rating"], review["variant"], review["images"])
```

The same code is in [`examples/quickstart.py`](examples/quickstart.py).

## Use cases

- **Supplier vetting**
- **Product quality checks**
- **Dropshipping research**
- **Sentiment analysis**

## What it does

Walks the reviews on an AliExpress product, including buyer photos, the
variant each buyer actually bought, and the seller's responses.

Wraps the Scrapier `aliexpress-reviews` endpoint.

## Three ways to call

```python
# 1. A list. For scripts and one-liners.
rows = client.reviews(product_id, max_items=100)

# 2. A generator. Streams, so you can stop early and stop paying.
for row in client.iter_reviews(product_id):
    handle(row)

# 3. A page at a time. You hold the cursor, so you can resume later.
page = client.reviews_page(product_id)
save(page.items)
while page.has_more:
    page = client.reviews_page(cursor=page.next_cursor)
    save(page.items)
```

A `Page` carries the rows plus the envelope:

```python
page.items          # the rows
page.next_cursor    # opaque string, or None
page.has_more       # bool
page.raw_responses  # upstream payloads, when raw_data=True
page.data           # the whole envelope
len(page)           # number of rows
```

## Fields you actually get back

Observed on live responses, not copied from a schema.

| Field | Notes |
|---|---|
| `review_id`, `url` | identity |
| `text`, `title` | the review |
| `rating` | the score |
| `author`, `verified` | who wrote it |
| `published_at` | when |
| `images` | buyer photos |
| `variant` | which option they bought |
| `helpful_votes` | engagement |
| `language`, `translated` | the original language and the translation |
| `responses` | the seller's replies |
| `product_average_rating`, `product_total_reviews` | the product's own totals, repeated on every row |

## Options

| Argument | What it does |
|---|---|
| `review_filter` | Keep only reviews matching this. A digit filters by star rating; ``image`` keeps only reviews with photos; ``additional`` keeps follow-up reviews; ``local`` keeps same-country buyers. One of: `all`, `1`, `2`, `3`, `4`, `5`, `image`, `additional`, `local`. |
| `sort_by` | Review order. One of: `default`, `newest`. |

## Quirks worth knowing

**Rows are snake_case here**, while ``scrapier-aliexpress-products``
returns camelCase. Each mirrors its own upstream payload.

``review_filter="image"`` is the useful one for product research: it
keeps only reviews with buyer photos, which is where the real condition
of an item shows up.

``product_average_rating`` and ``product_total_reviews`` are repeated on
every row rather than sitting in the envelope, so reading them off the
first row is enough.

## Controlling what you spend

Each page is a billable request, so bound a broad walk:

```python
client.reviews(product_id, max_items=200)   # stop after 200 rows
client.reviews(product_id, max_pages=5)     # stop after 5 requests
```

`max_items` truncates mid-page rather than buying another page to fill a
quota. Checking your balance is free:

```python
print(client.credits())
print(client.account())
```

## Async

`AsyncAliExpressReviews` exposes every method `AliExpressReviews` does,
with identical arguments.

```python
import asyncio
from scrapier_aliexpress_reviews import AsyncAliExpressReviews

async def main():
    async with AsyncAliExpressReviews() as client:
        rows = await client.reviews(product_id)

asyncio.run(main())
```

## Bulk jobs

For hundreds of inputs, submit one background job instead of paging:

```python
job = client.bulk([...], max_items=1000)   # up to 10,000 per input
print(job.job_id, job.status)

rows = job.wait(timeout=1800, poll_interval=5)
```

Reattach from another process with `client.job(job_id)`, then read
`job.data`.

Submits are deduplicated server-side on the request parameters, so an
identical submit returns the job the first one created — including when
that job **failed**. Vary a parameter to force a fresh attempt.

## Errors

Everything derives from `ScrapierError`, so one `except` can catch the
lot while you still get to be specific when it matters.

```python
from scrapier_aliexpress_reviews import InsufficientCreditsError, RateLimitError, ScrapierError

try:
    rows = client.reviews(product_id)
except InsufficientCreditsError as exc:
    print(f"out of credits: {exc.balance} left, {exc.required} needed")
except RateLimitError as exc:
    print(f"slow down for {exc.retry_after}s")
except ScrapierError as exc:
    print(f"something else: {exc}")
```

| Exception | When |
|---|---|
| `ConfigurationError` | no API key, or a reserved parameter was passed |
| `TransportError` | the request never got a response |
| `BadRequestError` | 400 — bad input |
| `AuthenticationError` | 401 — bad or missing key |
| `InsufficientCreditsError` | 402 with a balance — carries `.balance` and `.required` |
| `NotFoundError` | 404 |
| `RateLimitError` | 429 — carries `.retry_after` |
| `ScrapeTimeoutError` | 504 — the scrape itself ran out of time |
| `ServiceUnavailableError` | 503 |
| `ServerError` | 5xx |
| `JobFailedError` | a bulk job finished in `failed` — carries `.errors` |
| `APIError` | the base for anything with a status code |

429, 503, 5xx and transport failures are retried automatically with
jittered backoff that honours `Retry-After`. 400, 401, 404 and a 402
about your balance are not — retrying those only wastes time.

## Command line

```bash
export SCRAPIER_API_KEY=sk_live_...

scrapier-aliexpress-reviews <product_id> --max-items 50 --jsonl
```

JSON on stdout and nothing else, so it pipes. Global flags (`--api-key`,
`--base-url`, `--timeout`, `--jsonl`, `--indent`) work anywhere on the
line. Exit codes: `0` success, `2` usage or configuration, `3` API
error.

## Client reference

```python
AliExpressReviews(
    api_key=None,        # falls back to $SCRAPIER_API_KEY
    base_url=None,       # falls back to $SCRAPIER_BASE_URL, then the default
    timeout=180.0,
    max_retries=3,       # for 429/503/5xx and transport failures
    http_client=None,    # bring your own httpx.Client
)
```

The key is sent in the `X-API-Key` header only — never in a URL or a
request body, so it will not end up in a proxy log.

Every call also accepts `method="GET"` if you would rather the
parameters went in the query string, `use_proxy=True` to route the
scrape through Scrapier's proxy pool, and `raw_data=True` to get the
upstream payloads instead of parsed rows.

Python 3.9+. The only dependency is `httpx`. Ships `py.typed`.

## FAQ

### Is this AliExpress Reviews Scraper free?
The client code is MIT-licensed. It needs a Scrapier API key, and requests are
billed in credits; failed requests are not billed. See
[pricing](https://scrapier.io/pricing?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper). You can start without a credit card.

### Do I need proxies or a headless browser?
No. The scrape runs on Scrapier's servers and returns JSON.

### How do I scrape in bulk?
Use [bulk jobs](#bulk-jobs): submit many inputs as one background job, then `job.wait()`.

### Can an AI agent use this?
Yes. See [`AGENTS.md`](AGENTS.md), or connect the
[Scrapier MCP server](https://docs.scrapier.io/ai/mcp/?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper).

## More from Scrapier

180+ endpoints across 35+ platforms: [browse them all](https://github.com/get-scrapier).

## Support

[Open an issue](https://github.com/get-scrapier/AliExpress-Reviews-Scraper/issues) or read the [docs](https://docs.scrapier.io/?utm_source=github&utm_medium=referral&utm_content=aliexpress-reviews-scraper).

## License

MIT. See [LICENSE](LICENSE).
