from flask import Blueprint, jsonify, request

from utils.tasks import scrape_all_task

search_blueprint = Blueprint("search", __name__)

@search_blueprint.route("/all", methods=["POST"])
def search():
    body = request.get_json(silent=True) or []

    if not isinstance(body, list):
        return jsonify({"error": "payload must be an array"}), 400

    job = scrape_all_task.delay(body)

    return jsonify({
        "job_id": job.id,
        "status": "queued"
    }), 200