from twikit import Client, TooManyRequests
from twikit.errors import NotFound
from datetime import datetime, timedelta, date
from random import randint
import os
import httpx
import asyncio
import argparse

from .exception import RateLimitException, ConnectionException

DEFAULT_START_DATE = date.today().isoformat()
DEFAULT_NUM_DAYS = 1
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

COOKIES_FILE = os.path.join(BASE_DIR, "cookies.json")

MEDIA_PATH = os.path.join(BASE_DIR, "images")


def load_cookies_or_fail(client):
    if not os.path.exists(COOKIES_FILE):
        raise RuntimeError(
            "cookies.json not found. "
            "Login via browser and export cookies first."
        )

    print(f"{datetime.now()} - Loading cookies")
    client.load_cookies(COOKIES_FILE)


async def retry_async(
    func,
    *args,
    retries: int = 3,
    base_delay: int = 2,
    backoff: float = 2.0,
    retry_on: tuple = (Exception,),
    **kwargs,
):
    """
    Generic async retry helper.
    """
    last_exc = None

    for attempt in range(1, retries + 1):
        try:
            return await func(*args, **kwargs)
        except retry_on as exc:
            last_exc = exc
            delay = base_delay * (backoff ** (attempt - 1))
            print(
                f"{datetime.now()} - Retry {attempt}/{retries} after {delay:.1f}s "
                f"due to {type(exc).__name__}: {exc}"
            )
            await asyncio.sleep(delay)

    raise last_exc


async def get_tweets(client, query, tweets, retries=3):
    """
    Search tweet or paginate.
    Retry on NotFound/Connection issues.
    """
    async def _get():
        if tweets is None:
            print(f"{datetime.now()} - Searching tweets...")
            return await client.search_tweet(query, product="Top")

        wait_time = randint(5, 10)
        print(f"{datetime.now()} - Fetching next page after {wait_time}s")
        await asyncio.sleep(wait_time)
        return await tweets.next()

    return await retry_async(
        _get,
        retries=retries,
        base_delay=2,
        backoff=2.0,
        retry_on=(NotFound, httpx.HTTPError, ConnectionError),
    )


async def download_media(media, path, image_paths, retries=3):
    for attempt in range(1, retries + 1):
        try:
            await media.download(path)
            image_paths.append(path)
            return
        except httpx.ConnectTimeout:
            await asyncio.sleep(5)
        except Exception as e:
            print(f"Media error: {e}")
            break

    image_paths.append("failed")


def run_x_scraper_sync(query, start_date, num_days, download_media_flag):
    return asyncio.run(
        run_x_scraper(
            query=query,
            start_date=start_date,
            num_days=num_days,
            download_media_flag=download_media_flag,
        )
    )


async def run_x_scraper(
    query: str,
    start_date: str,
    num_days: int,
    download_media_flag: bool,
):
    os.makedirs(MEDIA_PATH, exist_ok=True)

    client = Client(language="en-US")
    load_cookies_or_fail(client)

    all_tweets = []
    tweet_count = 0

    start = datetime.strptime(start_date, "%Y-%m-%d")

    for offset in range(num_days):
        since = (start + timedelta(days=offset)).strftime("%Y-%m-%d")
        until = (start + timedelta(days=offset + 1)).strftime("%Y-%m-%d")

        search_query = f'{query} since:{since} until:{until}'
        tweets = None
        daily = []

        while True:
            try:
                tweets = await get_tweets(client, search_query, tweets)

            except TooManyRequests as e:
                reset = datetime.fromtimestamp(e.rate_limit_reset)
                retry_after = max(0, int((reset - datetime.now()).total_seconds()))
                print(f"Rate limited. Retry after {retry_after}s")
                raise RateLimitException(retry_after=retry_after)

            except ConnectionError as e:
                raise ConnectionException(str(e))

            except Exception as e:
                print(f"{datetime.now()} - Fatal error: {e}")
                raise

            if not tweets:
                break

            for t in tweets:
                if t.lang not in ("in", "en"):
                    continue

                tweet_count += 1
                image_paths = []

                if download_media_flag and getattr(t, "media", None):
                    for i, media in enumerate(t.media):
                        path = os.path.join(MEDIA_PATH, f"{tweet_count}_{i}.jpg")
                        await download_media(media, path, image_paths)

                daily.append({
                    "id": tweet_count,
                    "username": t.user.screen_name,
                    "name": t.user.name,
                    "text": t.full_text or t.text,
                    "hashtags": t.hashtags or [],
                    "created_at": (
                        t.created_at_datetime.strftime("%Y-%m-%d %H:%M:%S")
                        if t.created_at_datetime else None
                    ),
                    "metrics": {
                        "retweets": t.retweet_count or 0,
                        "likes": t.favorite_count or 0,
                        "replies": t.reply_count or 0,
                    },
                    "media": image_paths,
                })

        all_tweets.extend(daily)
        print(f"{since}: {len(daily)} tweets")

    print(f"Done. Total tweets: {len(all_tweets)}")
    return all_tweets


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--start-date", default=DEFAULT_START_DATE, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--days", type=int, default=DEFAULT_NUM_DAYS, help="Number of days to scrape")
    parser.add_argument("--download-media", action="store_true", help="Download media images")

    args = parser.parse_args()

    asyncio.run(
        run_x_scraper(
            query=args.query,
            start_date=args.start_date,
            num_days=args.days,
            download_media_flag=args.download_media,
        )
    )
