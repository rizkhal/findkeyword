import redis, json

from utils.celery import celery
from scraper.youtube.app import run_youtube_scraper
from scraper.x.app import run_x_scraper_sync
from utils.logger import sse_log

redis_client = redis.Redis(host="localhost", port=6379, db=0)

def log(job_id, msg, done=False):
    payload = {"msg": msg, "done": done}
    redis_client.publish(job_id, json.dumps(payload))

PLATFORMS = {
    "x": run_x_scraper_sync,
    "youtube": run_youtube_scraper,
}

@celery.task
def scrape_task(platform, params):
    job_id = scrape_task.request.id

    if platform not in PLATFORMS:
        raise ValueError("Unsupported platform")

    log(job_id, f"Start scraping {platform}")
    sse_log(job_id, f"Start scraping {platform}")

    result = PLATFORMS[platform](**params)

    log(job_id, f"Finished scraping. Total: {len(result)} items", done=True)
    sse_log(job_id, f"Finished scraping. Total: {len(result)} items")

    return result
