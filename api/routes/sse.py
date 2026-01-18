from flask import Blueprint, Response, stream_with_context
import redis, json, time
from lib.redis import redis_client

sse_blueprint = Blueprint("sse", __name__)

@sse_blueprint.route("/events/sse/<job_id>")
def events(job_id):
    pubsub = redis_client.pubsub(ignore_subscribe_messages=True)
    pubsub.subscribe(f"scrape_log:{job_id}")

    def event_stream():
        try:
            while True:
                message = pubsub.get_message()
                if message and message["type"] == "message":
                    data = message["data"]
                    yield f"data: {data}\n\n"

                    try:
                        obj = json.loads(data)
                        if obj.get("done"):
                            break
                    except:
                        pass

                # keepalive setiap 1 detik
                yield ":\n\n"
                time.sleep(1)

        finally:
            pubsub.close()

    return Response(
        stream_with_context(event_stream()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
