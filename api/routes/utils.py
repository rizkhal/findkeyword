from datetime import datetime, date

def build_x_params(item):
    source = item["source"]
    keywords = item["keywords"]
    settings = item.get("settings", {})

    query = " ".join(keywords)

    if source == "x":
        start_date = settings.get("since", date.today().isoformat())
        until_date = settings.get("until", start_date)

        d1 = datetime.fromisoformat(start_date)
        d2 = datetime.fromisoformat(until_date)
        num_days = (d2 - d1).days + 1
        if num_days < 1:
            num_days = 1

        return source, {
            "query": query,
            "start_date": start_date,
            "num_days": num_days,
            "download_media_flag": False
        }

    elif source == "youtube":
        return source, {
            "query": query,
            "max_results": settings.get("max_results", 10)
        }

    else:
        return None, None
