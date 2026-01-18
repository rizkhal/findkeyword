from twikit import Client, TooManyRequests
from datetime import datetime, timedelta
from random import randint
import aiofiles
import json
import os
import httpx
import asyncio
import argparse

DEFAULT_START_DATE = "2025-01-01"
DEFAULT_NUM_DAYS = 2

cookies_file = "cookies.json"
folder_path = os.path.join(os.getcwd(), "images")

class RateLimitException(Exception):
    def __init__(self, retry_after=None, message="Rate limited"):
        self.retry_after = retry_after
        super().__init__(message)

class ConnectionException(Exception):
    def __init__(self, message="Connection failed"):
        super().__init__(message)

async def get_tweets(client, query, tweets):
    if tweets is None:
        print(f"{datetime.now()} - Searching tweets...")
        return await client.search_tweet(query, product="Top")

    wait_time = randint(5, 10)
    print(f"{datetime.now()} - Fetching next page after {wait_time}s")
    await asyncio.sleep(wait_time)
    return await tweets.next()


def load_cookies_or_fail(client):
    if not os.path.exists(cookies_file):
        raise RuntimeError(
            "cookies.json not found. "
            "Login via browser and export cookies first."
        )

    print(f"{datetime.now()} - Loading cookies")
    client.load_cookies(cookies_file)


async def save_json(file_path, data):
    async with aiofiles.open(file_path, "w", encoding="utf-8") as f:
        await f.write(json.dumps(data, ensure_ascii=False, indent=2))


async def load_json(file_path):
    if not os.path.exists(file_path):
        return []

    async with aiofiles.open(file_path, "r", encoding="utf-8") as f:
        content = await f.read()
        return json.loads(content) if content.strip() else []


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


async def run_x_scraper(
    query: str,
    start_date: str,
    num_days: int,
    download_media_flag: bool,
    output_file: str | None = None,
):
    os.makedirs(folder_path, exist_ok=True)

    client = Client(language="en-US")
    load_cookies_or_fail(client)

    # Kalau output_file diisi -> load existing
    all_tweets = await load_json(output_file) if output_file else []
    tweet_count = len(all_tweets)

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
                print(f"Rate limited. Retry after {int(retry_after)}s")
                raise RateLimitException(retry_after=retry_after)
            
            except ConnectionError as e:
                raise ConnectionException(str(e))

            if not tweets:
                break

            for t in tweets:
                if t.lang not in ("in", "en"):
                    continue

                tweet_count += 1
                image_paths = []

                if download_media_flag and getattr(t, "media", None):
                    for i, media in enumerate(t.media):
                        path = os.path.join(folder_path, f"{tweet_count}_{i}.jpg")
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

        # Save only kalau output_file diisi
        if output_file:
            await save_json(output_file, all_tweets)

        print(f"{since}: {len(daily)} tweets")

    print(f"Done. Total tweets: {len(all_tweets)}")

    return all_tweets

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--start-date", default=DEFAULT_START_DATE, help="Start date (YYYY-MM-DD)")
    parser.add_argument("--days", type=int, default=DEFAULT_NUM_DAYS, help="Number of days to scrape")
    parser.add_argument("--download-media", action="store_true", help="Download media images")
    parser.add_argument("--output", default="tweets.json", help="Output JSON file name")

    args = parser.parse_args()

    asyncio.run(
        run_x_scraper(
            query=args.query,
            start_date=args.start_date,
            num_days=args.days,
            download_media_flag=args.download_media,
            output_file=args.output,
        )
    )
