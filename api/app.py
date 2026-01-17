from flask import Flask
from flask_cors import CORS

from routes.youtube import youtube_blueprint
from routes.health import health_blueprint
from routes.x import x_blueprint
from routes.search import search_blueprint

def create_app():
    app = Flask(__name__)

    app.register_blueprint(health_blueprint, url_prefix="/api/health")
    app.register_blueprint(search_blueprint, url_prefix="/api/search")
    app.register_blueprint(x_blueprint, url_prefix="/api/x")
    app.register_blueprint(youtube_blueprint, url_prefix="/api/youtube")

    CORS(app)

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
