from flask import Blueprint, jsonify, request
from datetime import datetime, date

from utils.tasks import scrape_task

search_blueprint = Blueprint("search", __name__)

def build_params(item):
    source = item["source"]
    keywords = item["keywords"]
    settings = item.get("settings", {})

    query = " ".join(keywords)

    if source == "x":
        start_date = settings.get("since", date.today().isoformat())
        until_date = settings.get("until", start_date)

        d1 = datetime.fromisoformat(start_date)
        d2 = datetime.fromisoformat(until_date)
        num_days = (d2 - d1).days + 1
        if num_days < 1:
            num_days = 1

        return source, {
            "query": query,
            "start_date": start_date,
            "num_days": num_days,
            "download_media_flag": False
        }

    elif source == "youtube":
        return source, {
            "query": query,
            "max_results": settings.get("max_results", 10)
        }

    else:
        return None, None


@search_blueprint.route("/all", methods=["POST"])
def search():
    body = request.get_json(silent=True) or []

    if not isinstance(body, list):
        return jsonify({"error": "payload must be an array"}), 400

    results = []

    for item in body:
        source = item.get("source")
        keywords = item.get("keywords", [])

        # validation
        if not source or not isinstance(keywords, list) or len(keywords) == 0:
            results.append({
                "source": source or "unknown",
                "error": "source or keywords missing/invalid"
            })
            continue

        source, params = build_params(item)

        # unsupported source
        if not source:
            results.append({
                "source": item.get("source"),
                "error": "source not supported"
            })
            continue

        # queue task
        job = scrape_task.delay(source, params)

        results.append({
            "source": source,
            "job_id": job.id,
            "status": "queued"
        })

    return jsonify(results), 200
