import logging
import json

from utils.celery import celery
from routes.utils import build_x_params
from scraper.youtube.app import run_youtube_scraper
from scraper.x.app import run_x_scraper_sync
from lib.redis import redis_client
from utils.logger import RedisSSEHandler

from utils.db import SessionLocal, ScrapeResult


def log(job_id, msg, done=False):
    payload = {"msg": msg, "done": done}
    redis_client.publish(f"scrape_log:{job_id}", json.dumps(payload))


PLATFORMS = {
    "x": run_x_scraper_sync,
    "youtube": run_youtube_scraper,
}


def save_to_db(job_id, platform, data):
    db = SessionLocal()
    try:
        db.add(ScrapeResult(
            job_id=job_id,
            platform=platform,
            data=data
        ))
        db.commit()
        log(job_id, f"Saved to db: {platform} in url {db.bind.url}")

    except Exception as e:
        db.rollback()
        log(job_id, f"Failed [{platform}]: {str(e)}")
        raise
    finally:
        db.close()

@celery.task
def scrape_task(platform, params):
    job_id = scrape_task.request.id

    if platform not in PLATFORMS:
        raise ValueError("Unsupported platform")

    log(job_id, f"Start scraping {platform}")

    result = PLATFORMS[platform](**params)

    save_to_db(job_id, platform, result)

    log(job_id, f"Finished scraping. Total: {len(result)} items", done=True)

    return result


@celery.task
def scrape_all_task(items):
    job_id = scrape_all_task.request.id

    handler = RedisSSEHandler(job_id)
    handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    logging.getLogger().addHandler(handler)

    for item in items:
        platform, params = build_x_params(item)

        if platform not in PLATFORMS:
            log(job_id, f"Skipping unsupported platform: {platform}")
            continue

        log(job_id, f"Start scraping {platform}")

        result = PLATFORMS[platform](**params)

        save_to_db(job_id, platform, result)

        log(job_id, f"Finished scraping {platform}. Total: {len(result)} items")

    log(job_id, "All platforms done", done=True)

    logging.getLogger().removeHandler(handler)

    return {"status": "done"}
