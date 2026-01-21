from flask import Blueprint, jsonify, request
from datetime import date

from jobs.scraper import scrape_task

x_blueprint = Blueprint("x", __name__)

@x_blueprint.route("/search", methods=["POST"])
def search():
    body = request.get_json(silent=True) or {}

    query = body.get("query")
    start_date = body.get("start_date", date.today().isoformat())
    num_days = int(body.get("num_days", 2))
    download_media_flag = bool(body.get("download_media", False))

    if not query:
        return jsonify({"error": "query is required"}), 400

    job = scrape_task.delay(
        "x",
        {
            "query": query,
            "start_date": start_date,
            "num_days": num_days,
            "download_media_flag": download_media_flag,
        }
    )

    return jsonify({"job_id": job.id}), 202
