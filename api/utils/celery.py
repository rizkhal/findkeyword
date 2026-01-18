from celery import Celery

celery = Celery(
    "scraper",
    broker_url="redis://127.0.0.1:6379/0",
    result_backend="redis://127.0.0.1:6379/0",
    include=["utils.tasks"]
)
