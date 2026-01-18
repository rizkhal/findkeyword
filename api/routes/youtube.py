from flask import Blueprint, jsonify, request

from scraper.youtube.app import run_youtube_scraper

youtube_blueprint = Blueprint("youtube", __name__)

@youtube_blueprint.route("/search", methods=["POST"])
def search():
    body = request.get_json(silent=True) or {}

    query = body.get("query")
    max_results = body.get("max_results", 10)

    if not query:
        return jsonify({"error": "query is required"}), 400

    result = run_youtube_scraper(query, max_results)
    return jsonify(result), 200
