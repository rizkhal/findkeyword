import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

COOKIES_FILE = os.path.join(BASE_DIR, "cookies.json")

def load_cookies_or_fail():
    if not os.path.exists(COOKIES_FILE):
        raise RuntimeError(
            f"cookies.json not found at {COOKIES_FILE}. "
            "Login Shopee via browser and export cookies first."
        )

    with open(COOKIES_FILE, "r", encoding="utf-8") as f:
        raw_cookies = json.load(f)

    cookies = {}

    for c in raw_cookies:
        domain = c.get("domain", "")
        name = c.get("name")
        value = c.get("value")

        if not name or not value:
            continue

        # filter domain shopee aja
        if "shopee.co.id" in domain:
            cookies[name] = value

    if not cookies:
        raise RuntimeError("No valid Shopee cookies found in cookies.json")

    return cookies
