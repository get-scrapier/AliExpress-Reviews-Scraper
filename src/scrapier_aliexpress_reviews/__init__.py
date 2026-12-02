"""Official Python client for the Scrapier ``aliexpress-reviews`` endpoint.

Scrape the reviews on any AliExpress product, with photos and variants.

Walks the reviews on an AliExpress product, including buyer photos, the
variant each buyer actually bought, and the seller's responses.

::

    from scrapier_aliexpress_reviews import AliExpressReviews

    client = AliExpressReviews(api_key="sk_live_...")   # or $SCRAPIER_API_KEY

    reviews = client.reviews(product_id,
                             review_filter="image",
                             max_items=100)
    for review in reviews:
        print(review["rating"], review["variant"], review["images"])

For many inputs at once there is ``client.bulk(...)``, which submits a
background job instead of paging.

:class:`AsyncAliExpressReviews` is the same surface, awaited.

One package per endpoint: this one wraps ``aliexpress-reviews`` and
nothing else. See the README for the other Scrapier endpoint packages.

Create a key at https://app.scrapier.io/dashboard/api-keys.
"""
from ._endpoints import ENDPOINT, ITEMS_KEY, SLUG, BULK_INPUT_KEY, REVIEW_FILTER_VALUES, SORT_BY_VALUES
from ._http import DEFAULT_BASE_URL, ENV_API_KEY, ENV_BASE_URL
from ._version import __version__
from .async_client import AsyncAliExpressReviews
from .client import AliExpressReviews
from .errors import (
    APIError,
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InsufficientCreditsError,
    JobFailedError,
    NotFoundError,
    RateLimitError,
    ScrapeTimeoutError,
    ScrapierError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
)
from .jobs import AsyncJob, Job
from .models import Page

__all__ = [
    "__version__",
    "AliExpressReviews",
    "AsyncAliExpressReviews",
    "Page",
    "Job",
    "AsyncJob",
    "ScrapierError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "ScrapeTimeoutError",
    "ServerError",
    "JobFailedError",
    "DEFAULT_BASE_URL",
    "ENV_API_KEY",
    "ENV_BASE_URL",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "BULK_INPUT_KEY",
    "REVIEW_FILTER_VALUES",
    "SORT_BY_VALUES",
]
