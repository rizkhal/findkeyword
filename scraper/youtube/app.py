import json
import os
import argparse
import asyncio
from datetime import datetime
from pathlib import Path

from yt_dlp import YoutubeDL


BASE_DIR = Path(__file__).resolve().parent
JSON_FILE = BASE_DIR / "results.json"


def search_youtube(query: str, max_results: int = 50):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "extract_flat": True,
        "dump_single_json": True,
        "default_search": "ytsearch",
        "noplaylist": True,
        "nocheckcertificate": True,
        "outtmpl": "%(id)s.%(ext)s",
    }

    with YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)

    return result


def save_to_json(data):
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def main(query: str, max_results: int = 50):
    print(f"[{datetime.now()}] Searching: {query}")
    result = search_youtube(query, max_results)

    # format output
    videos = []
    for item in result.get("entries", []):
        videos.append({
            "id": item.get("id"),
            "title": item.get("title"),
            "url": item.get("url"),
            "uploader": item.get("uploader"),
            "duration": item.get("duration"),
            "view_count": item.get("view_count"),
            "upload_date": item.get("upload_date"),
        })

    payload = {
        "query": query,
        "searched_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "results_count": len(videos),
        "videos": videos,
    }

    save_to_json(payload)
    print(f"[{datetime.now()}] Saved to {JSON_FILE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True, type=str, help="Search query")
    parser.add_argument("--max", default=50, type=int, help="Max results")
    args = parser.parse_args()

    main(args.query, args.max)
