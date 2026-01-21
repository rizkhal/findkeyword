import eventlet
eventlet.monkey_patch()

from flask import Flask
from flask_cors import CORS

from routes.x import x_blueprint
from routes.sse import sse_blueprint
from routes.health import health_blueprint
from routes.search import search_blueprint
from routes.youtube import youtube_blueprint
from routes.shopee import shopee_blueprint 

def create_app():
    app = Flask(__name__)

    app.register_blueprint(sse_blueprint)

    app.register_blueprint(health_blueprint, url_prefix="/api/health")
    app.register_blueprint(search_blueprint, url_prefix="/api/search")
    app.register_blueprint(x_blueprint, url_prefix="/api/x")
    app.register_blueprint(youtube_blueprint, url_prefix="/api/youtube")
    app.register_blueprint(shopee_blueprint, url_prefix="/api/shopee")

    CORS(app)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        threaded=True,
        use_reloader=True
    )

