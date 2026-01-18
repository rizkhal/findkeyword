from datetime import datetime

from .utils import fallback_thumbnail, get_best_thumbnail, search

def run_youtube_scraper(query: str, max_results: int = 10):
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
