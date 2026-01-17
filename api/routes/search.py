from flask import Blueprint, jsonify, request
import json
import asyncio
from datetime import datetime
from threading import Thread

from scraper.x.app import run_x_scraper
from scraper.youtube.app import search_youtube
from utils.db import init_db, get_cache, set_cache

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

    if source == "x":
        start_date = settings.get("since", "2025-01-01")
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
        result = search_youtube(query, max_results)
        return {"source": "youtube", "query": query, "settings": settings, "data": result}

    else:
        return {"source": source, "error": "source not supported"}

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

        # 💥 FORCE fetch → skip cache
        if force:
            fresh = fetch_and_cache(item)
            set_cache(key, fresh)
            results.append({**fresh, "cached": False, "forced": True})
            continue

        cached = get_cache(key)

        # kalau cache ada
        if cached:
            age = (datetime.utcnow() - cached["updated_at"]).total_seconds()
            ttl = get_ttl(source, settings)

            # cache masih fresh
            if age < ttl:
                results.append({**cached["payload"], "cached": True})
                continue

            # cache expired → return cache dulu, lalu refresh background
            results.append({**cached["payload"], "cached": True, "expired": True})

            def background_refresh():
                fresh = fetch_and_cache(item)
                set_cache(key, fresh)

            Thread(target=background_refresh).start()
            continue

        # kalau cache belum ada → fetch langsung
        fresh = fetch_and_cache(item)
        set_cache(key, fresh)
        results.append({**fresh, "cached": False})

    return jsonify(results), 200
