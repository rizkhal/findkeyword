import redis
import json
from datetime import datetime

redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

def sse_log(job_id, message, done=False):
    payload = {
        "job_id": job_id,
        "message": message,
        "done": done,
        "ts": datetime.now().isoformat()
    }

    redis_client.publish(f"scrape_log:{job_id}", json.dumps(payload))
