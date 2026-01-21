from flask import Blueprint, jsonify, request

from jobs.scraper import scrape_task

youtube_blueprint = Blueprint("youtube", __name__)

@youtube_blueprint.route("/search", methods=["POST"])
def search():
    body = request.get_json(silent=True) or {}

    query = body.get("query")
    max_results = body.get("max_results", 10)

    if not query:
        return jsonify({"error": "query is required"}), 400

    task = scrape_task.delay("youtube", {"query": query, "max_results": max_results})

    return jsonify({"job_id": task.id}), 200
