from typing import Optional
from datetime import datetime
from yt_dlp import YoutubeDL


def search(query: str, max_results: int = 10):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "extract_flat": True,
        "dump_single_json": True,
        "default_search": "ytsearch",
        "noplaylist": True,
        "nocheckcertificate": True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(
            f"ytsearch{max_results}:{query}",
            download=False
        )


def get_best_thumbnail(item: Optional[dict]):
    if not item:
        return None

    thumbnails = item.get("thumbnails") or []
    if thumbnails:
        # ambil resolusi paling besar (biasanya di akhir)
        return thumbnails[-1].get("url")

    return item.get("thumbnail")


def fallback_thumbnail(video_id: Optional[str]):
    if not video_id:
        return None
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def search_youtube(query: str, max_results: int = 10):
    raw = search(query, max_results)

    videos = []
    for item in raw.get("entries", []):
        video_id = item.get("id")

        thumbnail = (
            get_best_thumbnail(item)
            or fallback_thumbnail(video_id)
        )

        videos.append({
            "id": video_id,
            "title": item.get("title"),
            "url": item.get("url"),
            "uploader": item.get("uploader"),
            "duration": item.get("duration"),
            "view_count": item.get("view_count"),
            "upload_date": item.get("upload_date"),
            "thumbnail": thumbnail,
        })

    return {
        "query": query,
        "searched_at": datetime.utcnow().isoformat(),
        "results_count": len(videos),
        "videos": videos,
    }
