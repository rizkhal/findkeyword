from flask import Blueprint, jsonify, request
from scraper.youtube.sample import search_youtube

youtube_blueprint = Blueprint("youtube", __name__)

@youtube_blueprint.route("/search", methods=["POST"])
def index():
    body = request.get_json(silent=True) or {}

    query = body.get("query")
    max_results = body.get("max_results", 10)

    if not query:
        return jsonify({"error": "query is required"}), 400

    result = search_youtube(query, max_results)
    return jsonify(result), 200
