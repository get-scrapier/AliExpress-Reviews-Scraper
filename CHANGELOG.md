# Changelog

All notable changes to `scrapier-aliexpress-reviews` are recorded here.
This project follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-10-28

First release. Wraps the `aliexpress-reviews` endpoint.

### Added

- `AliExpressReviews` and `AsyncAliExpressReviews`, with identical surfaces.
- `reviews`, `iter_reviews` and `reviews_page`, bounded by `max_items` and `max_pages`, with a repeated-cursor guard so a server that re-serves a cursor cannot bill an endless loop.
- `bulk()` and `job()` for the v1 background job form, with `Job`/`AsyncJob` handles that poll, wait and reattach by id.
- Accepted values exported as `REVIEW_FILTER_VALUES`, `SORT_BY_VALUES`, so a caller can validate before spending a request.
- A typed error hierarchy under `ScrapierError`, including `InsufficientCreditsError` carrying `.balance` and `.required`, and `RateLimitError` carrying `.retry_after`. 429/503/5xx and transport failures retry with jittered backoff; 400/401/404 and a 402 about the balance do not.
- `scrapier-aliexpress-reviews` command-line tool, JSON-only on stdout.
- `fetch()` as an escape hatch for parameters not yet wrapped.
- `py.typed`, so type checkers see the annotations.

### Renamed parameters

The wire name is kept in `_params.py` and nowhere else:

- `product_id` for the wire's `product_ids`.

### Notes on the API

Measured against the live endpoint and documented in the README rather
than smoothed over:

- **Rows are snake_case here**, while ``scrapier-aliexpress-products``
returns camelCase. Each mirrors its own upstream payload.

- ``review_filter="image"`` is the useful one for product research: it
keeps only reviews with buyer photos, which is where the real condition
of an item shows up.

- ``product_average_rating`` and ``product_total_reviews`` are repeated
on every row rather than sitting in the envelope, so reading them off
the first row is enough.

[0.1.0]: https://github.com/devscraper-007/scrapier-aliexpress-reviews/releases/tag/v0.1.0
