from utils.celery import celery
from scraper.youtube.app import run_youtube_scraper
import redis, json

redis_client = redis.Redis(host="localhost", port=6379, db=0)

def log(job_id, msg, done=False):
    payload = {"msg": msg, "done": done}
    redis_client.publish(job_id, json.dumps(payload))

@celery.task
def youtube_scrape_task(query, max_results):
    job_id = youtube_scrape_task.request.id

    log(job_id, f"Start scraping YouTube for '{query}'")

    result = run_youtube_scraper(query, max_results)

    log(job_id, f"Finished scraping. Total: {len(result)} items", done=True)

    return result
