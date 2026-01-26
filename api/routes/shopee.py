from flask import Blueprint, jsonify, request
from scraper.shopee.app import shopee_search_full

shopee_blueprint = Blueprint("shopee", __name__, url_prefix="/shopee")

@shopee_blueprint.route("/search", methods=["GET"])
def search():
    keyword = request.args.get("keyword")
    limit = int(request.args.get("limit", 10))

    if not keyword:
        return jsonify({"error": "keyword is required"}), 400

    try:
        print('keyword', keyword)
        data = shopee_search_full(keyword, limit)
    except Exception as e:
        return jsonify({
            "error": "scrape failed",
            "detail": str(e)
        }), 500

    return jsonify({
        "keyword": keyword,
        "count": len(data),
        "data": data
    })
