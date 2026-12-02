"""AliExpress Reviews Scraper: quickstart.

    export SCRAPIER_API_KEY=sk_live_...
    python examples/quickstart.py
"""
from scrapier_aliexpress_reviews import AliExpressReviews

product_id = "REPLACE_ME"

client = AliExpressReviews()  # reads SCRAPIER_API_KEY

reviews = client.reviews(product_id,
                         review_filter="image",
                         max_items=100)
for review in reviews:
    print(review["rating"], review["variant"], review["images"])
