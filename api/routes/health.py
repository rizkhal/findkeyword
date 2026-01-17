
from flask import Blueprint, jsonify

health_blueprint = Blueprint("health", __name__)

@health_blueprint.route("/")
def index():
    return jsonify({
        "status": 'ok',
    }), 200