from dotenv import load_dotenv
import os
import redis

load_dotenv()

redis_client = redis.Redis(
    host=os.getenv('REDIS_HOST', '127.0.0.1'),
    port=os.getenv('REDIS_PORT', 6379),
    db=0,
    decode_responses=True,
    socket_connect_timeout=5
)
