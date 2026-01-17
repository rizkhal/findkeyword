from flask import Blueprint, jsonify, request
import asyncio
from scraper.x.app import run_x_scraper

x_blueprint = Blueprint("x", __name__)

@x_blueprint.route("/search", methods=["POST"])
def search():
    body = request.get_json(silent=True) or {}

    query = body.get("query")
    start_date = body.get("start_date", "2025-01-01")
    num_days = int(body.get("num_days", 2))
    download_media_flag = bool(body.get("download_media", False))

    if not query:
        return jsonify({"error": "query is required"}), 400

    # RUN ASYNC -> SYNC
    result = asyncio.run(
        run_x_scraper(
            query=query,
            start_date=start_date,
            num_days=num_days,
            download_media_flag=download_media_flag,
            output_file=None,   # kalau mau save, isi nama file
        )
    )

    return jsonify(result), 200
