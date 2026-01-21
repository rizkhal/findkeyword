import logging
import json
from config.redis import redis_client

class RedisSSEHandler(logging.Handler):
    def __init__(self, job_id):
        super().__init__()
        self.job_id = job_id

    def emit(self, record):
        msg = self.format(record)
        payload = json.dumps({"msg": msg, "done": False})
        redis_client.publish(f"scrape_log:{self.job_id}", payload)
