def format_json(
    track: dict,
    lyrics: dict,
) -> dict:
    lines = lyrics.get("lines", [])

    return {
        "success": True,
        "synced": bool(lyrics.get("synced", False)),
        "track": {
            "videoId": track.get("videoId"),
            "title": track.get("title"),
            "artists": track.get("artists", []),
            "album": track.get("album"),
        },
        "lines": [
            {
                "id": line.get("id"),
                "start": line.get("start"),
                "end": line.get("end"),
                "text": line.get("text"),
            }
            for line in lines
        ],
    }
