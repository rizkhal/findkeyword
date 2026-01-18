from celery import Celery

celery = Celery(
    "scraper",
    broker_url="redis://localhost:6379/0",
    result_backend="redis://localhost:6379/0",
    include=["utils.tasks"]
)
