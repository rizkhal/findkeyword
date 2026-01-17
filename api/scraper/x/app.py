from twikit import Client, TooManyRequests
from datetime import datetime, timedelta
from configparser import ConfigParser
from random import randint
import aiofiles
import json
import os
import httpx
import asyncio
import argparse

START_DATE = datetime.strptime("2025-01-01", "%Y-%m-%d")
NUM_DAYS = 2

json_file = "tweets.json"
cookies_file = "cookies.json"
folder_path = os.path.join(os.getcwd(), "images")


async def get_tweets(client, query, tweets):
    if tweets is None:
        print(f"{datetime.now()} - Getting tweets...")
        return await client.search_tweet(query, product="Top")

    wait_time = randint(5, 10)
    print(f"{datetime.now()} - Getting next tweets after {wait_time}s")
    await asyncio.sleep(wait_time)
    return await tweets.next()


async def login_or_load_cookies(client, username, email, password):
    if os.path.exists(cookies_file):
        print(f"{datetime.now()} - Loading cookies")
        client.load_cookies(cookies_file)
        return

    print(f"{datetime.now()} - Logging in")
    await client.login(auth_info_1=username, auth_info_2=email, password=password)
    client.save_cookies(cookies_file)
    print(f"{datetime.now()} - Cookies saved")


async def save_tweets(data):
    async with aiofiles.open(json_file, "w", encoding="utf-8") as f:
        await f.write(json.dumps(data, ensure_ascii=False, indent=4))


async def load_existing_tweets():
    if not os.path.exists(json_file):
        return []

    async with aiofiles.open(json_file, "r", encoding="utf-8") as f:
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


async def run_x_scraper(query: str):
    os.makedirs(folder_path, exist_ok=True)

    config = ConfigParser()
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    config.read(os.path.join(BASE_DIR, "../config.ini"))

    client = Client(language="en-US")
    await login_or_load_cookies(
        client,
        config["X"]["username"],
        config["X"]["email"],
        config["X"]["password"],
    )

    all_tweets = await load_existing_tweets()
    tweet_count = len(all_tweets)

    for offset in range(NUM_DAYS):
        since = (START_DATE + timedelta(days=offset)).strftime("%Y-%m-%d")
        until = (START_DATE + timedelta(days=offset + 1)).strftime("%Y-%m-%d")

        search_query = f'{query} since:{since} until:{until}'
        tweets = None
        daily = []

        while True:
            try:
                tweets = await get_tweets(client, search_query, tweets)
            except TooManyRequests as e:
                reset = datetime.fromtimestamp(e.rate_limit_reset)
                await asyncio.sleep((reset - datetime.now()).total_seconds())
                continue

            if not tweets:
                break

            for t in tweets:
                if t.lang not in ("in", "en"):
                    continue

                tweet_count += 1
                image_paths = []

                if getattr(t, "media", None):
                    for i, media in enumerate(t.media):
                        path = os.path.join(folder_path, f"{tweet_count}_{i}.jpg")
                        await download_media(media, path, image_paths)

                daily.append({
                    "id": tweet_count,
                    "username": t.user.screen_name,
                    "name": t.user.name,
                    "text": t.full_text or t.text,
                    "hashtags": t.hashtags or [],
                    "created_at": t.created_at_datetime.strftime("%Y-%m-%d %H:%M:%S")
                    if t.created_at_datetime else None,
                    "metrics": {
                        "retweets": t.retweet_count or 0,
                        "likes": t.favorite_count or 0,
                        "replies": t.reply_count or 0,
                    },
                    "media": image_paths,
                })

        all_tweets.extend(daily)
        await save_tweets(all_tweets)
        print(f"{since}: {len(daily)} tweets")

    print(f"Done. Total tweets: {len(all_tweets)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True)
    args = parser.parse_args()

    asyncio.run(run_x_scraper(args.query))
