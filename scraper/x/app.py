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

# files
json_file = "tweets.json"
cookies_file = "cookies.json"
folder_path = os.path.join(os.getcwd(), "images")


async def get_tweets(client, query, tweets):
    if tweets is None:
        print(f"{datetime.now()} - Getting tweets...")
        tweets = await client.search_tweet(query, product="Top")
    else:
        wait_time = randint(5, 10)
        print(f"{datetime.now()} - Getting next tweets after {wait_time} seconds ...")
        await asyncio.sleep(wait_time)
        tweets = await tweets.next()

    return tweets


async def login_or_load_cookies(client, username, email, password):
    if os.path.exists(cookies_file):
        print(f"{datetime.now()} - Loading cookies from {cookies_file}")
        client.load_cookies(cookies_file)
    else:
        print(f"{datetime.now()} - Cookies not found. Logging in...")
        await client.login(auth_info_1=username, auth_info_2=email, password=password)
        client.save_cookies(cookies_file)
        print(f"{datetime.now()} - Cookies saved to {cookies_file}")


async def save_tweets_to_json(tweets_list):
    async with aiofiles.open(json_file, mode="w", encoding="utf-8") as file:
        await file.write(json.dumps(tweets_list, ensure_ascii=False, indent=4))


async def load_existing_tweets():
    if os.path.exists(json_file):
        async with aiofiles.open(json_file, mode="r", encoding="utf-8") as file:
            content = await file.read()
            return json.loads(content) if content.strip() else []
    return []


async def download_media_with_retry(media, file_path, image_paths, retries=3):
    for attempt in range(1, retries + 1):
        try:
            print(f"Download Attempt {attempt}: Downloading {media.media_url}")
            await media.download(file_path)
            image_paths.append(file_path)
            print(f"Downloaded to {file_path}")
            return True

        except httpx.ConnectTimeout:
            print(f"Timeout: Attempt {attempt}/{retries} failed.")
            if attempt < retries:
                await asyncio.sleep(5)

        except Exception as e:
            print(f"Error: {e}")
            break

    print(f"Failed after {retries} retries for {media.media_url}")
    image_paths.append("failed to download")
    return False


async def main(platform: str):
    # ensure folder exists
    os.makedirs(folder_path, exist_ok=True)

    # load config
    config = ConfigParser()
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    config.read(os.path.join(BASE_DIR, "../config.ini"))

    username = config["X"]["username"]
    email = config["X"]["email"]
    password = config["X"]["password"]

    client = Client(language="en-US")
    await login_or_load_cookies(client, username, email, password)

    all_tweets = await load_existing_tweets()
    tweet_count = 0

    for day_offset in range(NUM_DAYS):
        since_date = (START_DATE + timedelta(days=day_offset)).strftime("%Y-%m-%d")
        until_date = (START_DATE + timedelta(days=day_offset + 1)).strftime("%Y-%m-%d")

        if platform == "x":
            query = f'100 hari "Prabowo" since:{since_date} until:{until_date}'
        else:
            # nanti isi query youtube
            query = f'Prabowo since:{since_date} until:{until_date}'

        tweets = None
        daily_tweets = []

        while True:
            try:
                tweets = await get_tweets(client, query, tweets)
            except TooManyRequests as e:
                rate_limit_reset = datetime.fromtimestamp(e.rate_limit_reset)
                wait_time = (rate_limit_reset - datetime.now()).total_seconds()
                print(f"{datetime.now()} - Rate limit reached. Waiting until {rate_limit_reset}")
                await asyncio.sleep(wait_time)
                continue

            if not tweets:
                if daily_tweets:
                    all_tweets.extend(daily_tweets)
                    await save_tweets_to_json(all_tweets)
                    print(
                        f"{datetime.now()} - Saved {len(daily_tweets)} tweets for {since_date}. Total: {len(all_tweets)}"
                    )
                print(f"{datetime.now()} - No more tweets found for {since_date}. Moving to next day.")
                break

            for tweet in tweets:
                if tweet.lang in ["in", "en"]:
                    tweet_count += 1
                    image_paths = []

                    if hasattr(tweet, "media") and tweet.media:
                        for i, media in enumerate(tweet.media):
                            file_path = os.path.join(folder_path, f"media_{tweet_count}_{i}.jpg")
                            success = await download_media_with_retry(media, file_path, image_paths)
                            if not success:
                                print(f"⚠️ Skipping media for tweet {tweet_count} due to failed downloads.")
                                break

                    tweet_data = {
                        "tweet_count": tweet_count,
                        "unique_id": tweet.user.screen_name,
                        "username": tweet.user.name,
                        "text": tweet.full_text or tweet.text,
                        "hashtags": tweet.hashtags if tweet.hashtags else [],
                        "created_at": tweet.created_at_datetime.strftime("%Y-%m-%d %H:%M:%S")
                        if tweet.created_at_datetime
                        else None,
                        "retweet_count": tweet.retweet_count or 0,
                        "favorite_count": tweet.favorite_count or 0,
                        "reply_count": tweet.reply_count or 0,
                        "image_paths": image_paths,
                    }

                    daily_tweets.append(tweet_data)

            print(f"{datetime.now()} - Collected {len(daily_tweets)} tweets for {since_date}.")

    print(f"{datetime.now()} - Done! Total tweets collected: {tweet_count}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=["x", "youtube"], required=True)
    args = parser.parse_args()

    asyncio.run(main(args.platform))
