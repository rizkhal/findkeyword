from flask import Blueprint, jsonify, request
import httpx
import json
import asyncio
from datetime import datetime, date
from threading import Thread

from scraper.youtube.app import run_youtube_scraper
from utils.db import init_db, get_cache, set_cache
from scraper.x.app import run_x_scraper, RateLimitException

search_blueprint = Blueprint("search", __name__)

TTL = {
    "x": 10 * 60,
    "youtube": 60 * 60
}

def build_cache_key(item):
    source = item["source"]
    keywords = ",".join(item["keywords"])
    settings = json.dumps(item.get("settings", {}), sort_keys=True)
    return f"{source}::{keywords}::{settings}"

def get_ttl(source, settings):
    default_ttl = TTL.get(source, 60)
    return settings.get("ttl", default_ttl)


def fetch_and_cache(item):
    source = item["source"]
    keywords = item["keywords"]
    settings = item.get("settings", {})

    query = " ".join(keywords)

    try:
        if source == "x":
            start_date = settings.get("since", date.today().isoformat())
            until_date = settings.get("until", start_date)

            d1 = datetime.fromisoformat(start_date)
            d2 = datetime.fromisoformat(until_date)
            num_days = (d2 - d1).days + 1
            if num_days < 1:
                num_days = 1

            result = asyncio.run(
                run_x_scraper(
                    query=query,
                    start_date=start_date,
                    num_days=num_days,
                    download_media_flag=False,
                    output_file=None,
                )
            )
            return {"source": "x", "query": query, "settings": settings, "data": result}

        elif source == "youtube":
            max_results = settings.get("max_results", 10)
            result = run_youtube_scraper(query, max_results)
            return {"source": "youtube", "query": query, "settings": settings, "data": result}

        else:
            return {"source": source, "error": "source not supported"}

    except httpx.ReadTimeout as e:
        return {
            "source": source,
            "query": query,
            "settings": settings,
            "data": [],
            "error": "timeout",
            "message": str(e),
        }

    except RateLimitException as e:
        return {
            "source": source,
            "query": query,
            "settings": settings,
            "data": [],
            "error": "rate_limited",
            "retry_after_seconds": e.retry_after or 60
        }


@search_blueprint.route("/all", methods=["POST"])
def search():
    init_db()
    body = request.get_json(silent=True) or []

    if not isinstance(body, list):
        return jsonify({"error": "payload must be an array"}), 400

    results = []

    for item in body:
        source = item.get("source")
        keywords = item.get("keywords", [])
        settings = item.get("settings", {})
        force = item.get("force", False)

        if not source or not isinstance(keywords, list) or len(keywords) == 0:
            continue

        key = build_cache_key(item)
        ttl = get_ttl(source, settings)

        # 💥 FORCE fetch → skip cache
        if force:
            fresh = fetch_and_cache(item)

            if fresh.get("error") == "timeout":
                cached = get_cache(key)
                if cached:
                    results.append({
                        **cached["payload"],
                        "cached": True,
                        "timeout": True,
                        "message": fresh.get("message")
                    })
                else:
                    results.append({**fresh, "cached": False})
                continue

            if fresh.get("error") == "rate_limited":
                cached = get_cache(key)
                if cached:
                    results.append({
                        **cached["payload"],
                        "cached": True,
                        "rate_limited": True,
                        "retry_after_seconds": fresh.get("retry_after_seconds")
                    })
                else:
                    results.append({**fresh, "cached": False})
                continue

            set_cache(key, fresh)
            results.append({**fresh, "cached": False, "forced": True})
            continue

        cached = get_cache(key)

        # kalau cache ada
        if cached:
            age = (datetime.utcnow() - cached["updated_at"]).total_seconds()

            # cache masih fresh
            if age < ttl:
                results.append({**cached["payload"], "cached": True})
                continue

            # cache expired → return cache dulu, lalu refresh background
            results.append({**cached["payload"], "cached": True, "expired": True})

            def background_refresh():
                fresh = fetch_and_cache(item)

                if fresh.get("error") in ["timeout", "rate_limited"]:
                    return

                set_cache(key, fresh)

            Thread(target=background_refresh).start()
            continue

        # kalau cache belum ada → return placeholder dan fetch background
        results.append({
            "source": source,
            "query": " ".join(keywords),
            "settings": settings,
            "data": [],
            "cached": False,
            "status": "fetching"
        })

        def background_fetch():
            fresh = fetch_and_cache(item)

            if fresh.get("error") in ["timeout", "rate_limited"]:
                return

            set_cache(key, fresh)

        Thread(target=background_fetch).start()

    return jsonify(results), 200
