from flask import Blueprint, Response, stream_with_context
import redis, json

sse_blueprint = Blueprint("sse", __name__)

redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

@sse_blueprint.route("/<job_id>")
def events(job_id):
    pubsub = redis_client.pubsub()
    pubsub.subscribe(f"scrape_log:{job_id}")

    def event_stream():
        for message in pubsub.listen():
            if message["type"] != "message":
                continue

            data = message["data"]
            yield f"data: {data}\n\n"

    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")
