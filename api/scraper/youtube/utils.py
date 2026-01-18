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

def get_best_thumbnail(item: dict | None):
    if not item:
        return None

    thumbnails = item.get("thumbnails") or []
    if thumbnails:
        # ambil resolusi paling besar (biasanya di akhir)
        return thumbnails[-1].get("url")

    return item.get("thumbnail")

def fallback_thumbnail(video_id: str | None):
    if not video_id:
        return None
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"