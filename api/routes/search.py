from flask import Blueprint, jsonify, request

from jobs.scraper import scrape_all_task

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


@search_blueprint.route("/get", methods=["GET"])
def get():
    return jsonify({
        'status': 'ok',
    }), 200


@search_blueprint.route("/detail/<job_id>", methods=["GET"])
def detail(job_id):
    return jsonify({
        'status': 'ok',
        'job_id': job_id,
    }), 200
