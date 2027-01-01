from utils.text import split_artists

def _get_text(data: dict | None) -> str | None:
    if not isinstance(data, dict):
        return None
    if "simpleText" in data:
        return data["simpleText"]
    runs = data.get("runs")
    if isinstance(runs, list):
        return "".join(
            run.get("text", "") for run in runs if isinstance(run, dict)
        ).strip() or None
    return None

def extract_track_metadata_from_next(response: dict, video_id: str) -> dict:
    """
    Extract title, artist, artists, and album from WEB_REMIX /next response
    so track metadata is always available even when querying by videoId directly.
    """
    title = None
    artist = None
    album = None

    def walk(node):
        nonlocal title, artist, album
        if isinstance(node, dict):
            panel = node.get("playlistPanelVideoRenderer")
            if isinstance(panel, dict) and panel.get("videoId") == video_id:
                if not title:
                    title = _get_text(panel.get("title"))
                long_byline = _get_text(panel.get("longBylineText"))
                short_byline = _get_text(panel.get("shortBylineText"))
                byline = long_byline or short_byline
                if byline:
                    parts = [p.strip() for p in byline.split("•") if p.strip()]
                    if parts and not artist:
                        artist = parts[0]
                    if len(parts) >= 2 and not album:
                        candidate_album = parts[1]
                        if not candidate_album.isdigit():
                            album = candidate_album
                return

            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(response.get("contents", {}))

    return {
        "title": title,
        "artist": artist,
        "artists": split_artists(artist, title),
        "album": album,
    }

def extract_lyrics_endpoint(response: dict) -> dict | None:
    """
    Extract Lyrics Browse Endpoint from WEB_REMIX /next response.
    """
    tabs = (
        response.get("contents", {})
        .get("singleColumnMusicWatchNextResultsRenderer", {})
        .get("tabbedRenderer", {})
        .get("watchNextTabbedResultsRenderer", {})
        .get("tabs", [])
    )

    for tab in tabs:
        endpoint = (
            tab.get("tabRenderer", {})
            .get("endpoint", {})
            .get("browseEndpoint")
        )

        if not endpoint:
            continue

        browse_id = endpoint.get("browseId", "")

        page_type = (
            endpoint.get(
                "browseEndpointContextSupportedConfigs", {}
            )
            .get("browseEndpointContextMusicConfig", {})
            .get("pageType")
        )

        if (
            browse_id.startswith("MPLYt")
            or page_type == "MUSIC_PAGE_TYPE_TRACK_LYRICS"
        ):
            return {
                "browseId": browse_id,
                "params": endpoint.get("params"),
            }

    return None

def find_timed_lyrics_array(data) -> list | None:
    """
    Recursively search for timedLyricsData list in ANDROID_MUSIC /browse response.
    """
    if isinstance(data, dict):
        if isinstance(data.get("timedLyricsData"), list):
            return data["timedLyricsData"]

        for value in data.values():
            result = find_timed_lyrics_array(value)
            if result is not None:
                return result

    elif isinstance(data, list):
        for value in data:
            result = find_timed_lyrics_array(value)
            if result is not None:
                return result

    return None

def extract_timed_lyrics(response: dict) -> tuple[list[dict], bool]:
    """
    Extract lyrics lines from timedLyricsData array.
    Returns (lines, synced).
    """
    items = find_timed_lyrics_array(response)

    if not items:
        return [], False

    raw_lines = []

    for item in items:
        if not isinstance(item, dict):
            continue

        text = item.get("lyricLine", "")
        if not isinstance(text, str):
            continue

        text = text.replace("\r", " ").replace("\n", " ").strip()
        if not text:
            continue

        cue = item.get("cueRange") or {}
        start = cue.get("startTimeMilliseconds")

        try:
            start = int(start) if start is not None else None
        except (ValueError, TypeError):
            start = None

        raw_lines.append({
            "text": text,
            "start": start,
        })

    if not raw_lines:
        return [], False

    synced = (
        all(line["start"] is not None for line in raw_lines)
        and any(line["start"] > 0 for line in raw_lines)
    )

    lines = []
    for index, line in enumerate(raw_lines):
        start_val = max(0, line["start"]) if (synced and line["start"] is not None) else None
        lines.append({
            "id": index + 1,
            "start": start_val,
            "end": None,
            "text": line["text"],
        })

    if synced:
        for index in range(len(lines) - 1):
            lines[index]["end"] = lines[index + 1]["start"]

    return lines, synced

def extract_plain_lyrics(response: dict) -> str | None:
    """
    Extract plain lyrics if available as a fallback.
    """
    contents = response.get("contents", {})

    lyrics_data = (
        contents.get("lyricsModel", {})
        .get("lyricsData", {})
    )

    lyrics_text = lyrics_data.get("lyrics")

    if isinstance(lyrics_text, str):
        return lyrics_text.strip() or None

    return None

def parse_lyrics(response: dict) -> dict | None:
    """
    Parse ANDROID_MUSIC lyrics response into normalized data.
    """
    lines, synced = extract_timed_lyrics(response)
    plain_text = extract_plain_lyrics(response)

    if not lines and not plain_text:
        return None

    if not plain_text and lines:
        plain_text = "\n".join(line["text"] for line in lines)

    contents = response.get("contents", {})
    metadata = (
        contents.get("timedLyricsModel", {})
        .get("lyricsData", {})
    )
    if not isinstance(metadata, dict):
        metadata = {}

    return {
        "title": metadata.get("title"),
        "artist": metadata.get("artist"),
        "album": metadata.get("album"),
        "synced": synced,
        "lines": lines,
        "plainText": plain_text,
    }
