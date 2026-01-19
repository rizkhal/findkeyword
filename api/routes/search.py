from flask import Blueprint, jsonify, request
from sqlalchemy import func

from utils.tasks import scrape_all_task
from utils.db import SessionLocal, ScrapeResult

search_blueprint = Blueprint("search", __name__)


@search_blueprint.route("/debug-db", methods=["GET"])
def debug_db():
    db = SessionLocal()
    url = str(db.bind.url)
    db.close()

    return {"db": url}, 200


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
    db = SessionLocal()

    jobs = (
        db.query(
            ScrapeResult.job_id,
            func.max(ScrapeResult.created_at).label("last_updated"),
            func.count(ScrapeResult.id).label("items")
        )
        .group_by(ScrapeResult.job_id)
        .order_by(func.max(ScrapeResult.created_at).desc())
        .all()
    )

    print("GET using DB:", db.bind.url)

    db.close()

    return jsonify([
        {
            "job_id": j.job_id,
            "last_updated": j.last_updated.isoformat(),
            "items": j.items
        }
        for j in jobs
    ]), 200


@search_blueprint.route("/detail/<job_id>", methods=["GET"])
def detail(job_id):
    db = SessionLocal()

    results = (
        db.query(ScrapeResult)
        .filter(ScrapeResult.job_id == job_id)
        .order_by(ScrapeResult.created_at.asc())
        .all()
    )

    db.close()

    if not results:
        return jsonify({"error": "job not found"}), 404

    # group by platform
    data = {}
    for r in results:
        data.setdefault(r.platform, []).append(r.data)

    return jsonify({
        "job_id": job_id,
        "platforms": data
    }), 200
