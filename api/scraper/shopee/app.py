from playwright.sync_api import sync_playwright
import re
from datetime import datetime

SEARCH_API_PATTERN = re.compile(r"/api/v4/search/search_items")
ITEM_API_PATTERN = re.compile(r"/api/v4/item/get")
SHOP_API_PATTERN = re.compile(r"/api/v4/shop/get_shop_detail")

def safe_get(d, *keys, default=None):
    for k in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(k, default)
    return d

def shopee_search_full(keyword: str, limit: int = 10):
    results = []

    print("PLAYWRIGHT START")
    with sync_playwright() as p:
        print("PLAYWRIGHT INIT OK")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            locale="id-ID",
            user_agent=(
                "Mozilla/5.0 (X11; Linux x86_64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()

        api_search = None

        def capture_search(res):
            nonlocal api_search
            if SEARCH_API_PATTERN.search(res.url):
                api_search = res

        page.on("response", capture_search)

        page.goto(f"https://shopee.co.id/search?keyword={keyword}",
                  wait_until="networkidle", timeout=60000)

        page.wait_for_timeout(3000)

        if not api_search:
            raise RuntimeError("Search API not captured")

        payload = api_search.json()
        items = payload.get("items", [])[:limit]

        for item in items:
            ib = item.get("item_basic", {})
            product_id = ib.get("itemid")
            shop_id = ib.get("shopid")

            # fetch item detail
            item_detail = {}
            shop_detail = {}

            def capture_item(res):
                nonlocal item_detail
                if ITEM_API_PATTERN.search(res.url):
                    item_detail = res.json().get("data", {})

            def capture_shop(res):
                nonlocal shop_detail
                if SHOP_API_PATTERN.search(res.url):
                    shop_detail = res.json().get("data", {})

            page.on("response", capture_item)
            page.on("response", capture_shop)

            page.goto(
                f"https://shopee.co.id/product/{shop_id}/{product_id}",
                wait_until="networkidle",
                timeout=60000
            )

            page.wait_for_timeout(2500)

            # fallback if not captured
            if not item_detail:
                item_detail = {"name": ib.get("name"), "price": ib.get("price", 0)}

            # parse shop location from DOM (if available)
            shop_location = None
            try:
                shop_location = page.locator("div:has-text('Lokasi')").first.inner_text()
            except:
                shop_location = None

            shop_name = safe_get(shop_detail, "shopname", default=None)

            results.append({
                "product": {
                    "product_id": product_id,
                    "shop_id": shop_id,
                    "name": safe_get(item_detail, "name", default=ib.get("name")),
                    "description": safe_get(item_detail, "description"),
                    "price": {
                        "min": safe_get(item_detail, "price_min", default=ib.get("price", 0)) / 100000,
                        "max": safe_get(item_detail, "price_max", default=ib.get("price", 0)) / 100000,
                        "currency": "IDR"
                    },
                    "rating": {
                        "star": safe_get(item_detail, "item_rating", "rating_star"),
                        "total_reviews": safe_get(item_detail, "item_rating", "rating_count")
                    },
                    "sold": {
                        "historical": safe_get(item_detail, "historical_sold", default=ib.get("historical_sold")),
                        "monthly": safe_get(item_detail, "sold", default=0)
                    },
                    "stock": safe_get(item_detail, "stock", default=0),
                    "categories": safe_get(item_detail, "categories", default=[]),
                    "brand": safe_get(item_detail, "brand", default="No Brand"),
                    "condition": safe_get(item_detail, "condition", default="Baru"),
                    "weight_gram": safe_get(item_detail, "weight", default=0),
                    "dimensions_cm": {
                        "length": safe_get(item_detail, "size", "length", default=0),
                        "width": safe_get(item_detail, "size", "width", default=0),
                        "height": safe_get(item_detail, "size", "height", default=0),
                    },
                    "variations": safe_get(item_detail, "models", default=[]),
                    "media": {
                        "images": [
                            f"https://cf.shopee.co.id/file/{img}"
                            for img in safe_get(item_detail, "images", default=[])
                        ],
                        "video": safe_get(item_detail, "video", default=None)
                    },
                    "product_link": f"https://shopee.co.id/product/{shop_id}/{product_id}",
                    "last_updated": datetime.now().isoformat()
                },
                "shop": {
                    "shop_id": shop_id,
                    "shop_name": shop_name,
                    "username": safe_get(shop_detail, "account", "username"),
                    "is_official_shop": safe_get(shop_detail, "is_official_shop"),
                    "is_preferred_shop": safe_get(shop_detail, "is_preferred_shop"),
                    "rating": {
                        "star": safe_get(shop_detail, "rating_star"),
                        "total_reviews": safe_get(shop_detail, "rating_count")
                    },
                    "followers": safe_get(shop_detail, "follower_count", default=0),
                    "following": safe_get(shop_detail, "following_count", default=0),
                    "response_rate": safe_get(shop_detail, "response_rate", default=0),
                    "response_time_minutes": safe_get(shop_detail, "response_time", default=0),
                    "joined_date": safe_get(shop_detail, "create_time"),
                    "location": {
                        "city": safe_get(shop_detail, "place", default=shop_location),
                        "province": None,
                        "country": "Indonesia"
                    },
                    "address": {
                        "full_address": None,
                        "postal_code": None,
                        "latitude": None,
                        "longitude": None
                    },
                    "shipping": {
                        "ships_from": shop_location,
                        "supported_couriers": safe_get(shop_detail, "supported_couriers", default=[])
                    },
                    "shop_link": f"https://shopee.co.id/shop/{shop_id}"
                }
            })

            page.off("response", capture_item)
            page.off("response", capture_shop)

        print("BROWSER LAUNCHED")
        browser.close()

    return results
