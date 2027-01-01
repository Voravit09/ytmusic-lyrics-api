import re

from utils.text import split_artists

DURATION_PATTERN = re.compile(r"^\d{1,2}:\d{2}(:\d{2})?$")
IGNORE_TYPE_LABELS = {
    "song",
    "video",
    "single",
    "ep",
    "album",
    "podcast",
    "episode",
    "เพลง",
    "วิดีโอ",
    "ซิงเกิล",
    "อัลบั้ม",
}

def get_text(data: dict | None) -> str | None:
    if not isinstance(data, dict):
        return None

    if "simpleText" in data:
        return data["simpleText"]

    runs = data.get("runs")

    if isinstance(runs, list):
        return "".join(
            run.get("text", "")
            for run in runs
            if isinstance(run, dict)
        ).strip() or None

    return None

def get_thumbnail(data: dict) -> str | None:
    thumbnails = (
        data.get("thumbnail", {})
        .get("musicThumbnailRenderer", {})
        .get("thumbnail", {})
        .get("thumbnails", [])
    )

    if not thumbnails:
        thumbnails = (
            data.get("thumbnail", {})
            .get("thumbnails", [])
        )

    if not thumbnails:
        return None

    return thumbnails[-1].get("url")

def parse_duration(text: str | None) -> str | None:
    if not text:
        return None

    cleaned = text.strip()
    if DURATION_PATTERN.fullmatch(cleaned):
        return cleaned

    return None

def extract_video_id(renderer: dict) -> str | None:
    video_id = renderer.get("videoId")
    if isinstance(video_id, str) and video_id:
        return video_id

    video_id = renderer.get("playlistItemData", {}).get("videoId")
    if isinstance(video_id, str) and video_id:
        return video_id

    overlay_video_id = (
        renderer.get("overlay", {})
        .get("musicItemThumbnailOverlayRenderer", {})
        .get("content", {})
        .get("musicPlayButtonRenderer", {})
        .get("playNavigationEndpoint", {})
        .get("watchEndpoint", {})
        .get("videoId")
    )
    if isinstance(overlay_video_id, str) and overlay_video_id:
        return overlay_video_id

    nav_video_id = (
        renderer.get("navigationEndpoint", {})
        .get("watchEndpoint", {})
        .get("videoId")
    )
    if isinstance(nav_video_id, str) and nav_video_id:
        return nav_video_id

    flex_columns = renderer.get("flexColumns", [])
    if flex_columns:
        runs = (
            flex_columns[0]
            .get("musicResponsiveListItemFlexColumnRenderer", {})
            .get("text", {})
            .get("runs", [])
        )
        for run in runs:
            vid = (
                run.get("navigationEndpoint", {})
                .get("watchEndpoint", {})
                .get("videoId")
            )
            if isinstance(vid, str) and vid:
                return vid

    return None

def _is_noise_part(part: str) -> bool:
    lower = part.casefold()
    if lower in IGNORE_TYPE_LABELS:
        return True
    if "view" in lower or "play" in lower or "การดู" in part or "การเล่น" in part:
        return True
    return False

def extract_metadata_from_flex(flex_columns: list[dict]) -> tuple[str | None, str | None, str | None]:
    artist = None
    album = None
    duration = None

    if len(flex_columns) < 2:
        return artist, album, duration

    meta_text = get_text(
        flex_columns[1]
        .get("musicResponsiveListItemFlexColumnRenderer", {})
        .get("text")
    )

    if meta_text:
        parts = [p.strip() for p in meta_text.split("•") if p.strip()]
        filtered = []

        for part in parts:
            if parse_duration(part):
                duration = part
                continue
            if _is_noise_part(part):
                continue
            filtered.append(part)

        if len(filtered) >= 1:
            artist = filtered[0]
        if len(filtered) >= 2:
            album = filtered[1]

    if len(flex_columns) >= 3:
        col2_text = get_text(
            flex_columns[2]
            .get("musicResponsiveListItemFlexColumnRenderer", {})
            .get("text")
        )
        if col2_text:
            dur = parse_duration(col2_text)
            if dur and not duration:
                duration = dur
            elif not album and not _is_noise_part(col2_text):
                album = col2_text

    return artist, album, duration

def parse_song_renderer(renderer: dict) -> dict | None:
    video_id = extract_video_id(renderer)
    if not video_id:
        return None

    flex_columns = renderer.get("flexColumns", [])

    title = None
    if flex_columns:
        title = get_text(
            flex_columns[0]
            .get("musicResponsiveListItemFlexColumnRenderer", {})
            .get("text")
        )

    if not title:
        title = get_text(renderer.get("title"))

    if not title:
        return None

    artist, album, duration = extract_metadata_from_flex(flex_columns)

    fixed_columns = renderer.get("fixedColumns", [])
    if not duration:
        for column in fixed_columns:
            column_renderer = column.get(
                "musicResponsiveListItemFixedColumnRenderer",
                {},
            )
            dur = parse_duration(get_text(column_renderer.get("text")))
            if dur:
                duration = dur
                break

    artists = split_artists(artist, title)

    return {
        "videoId": video_id,
        "title": title,
        "artists": artists,
        "album": album,
        "duration": duration,
        "thumbnail": get_thumbnail(renderer),
    }

def parse_card_shelf_renderer(card_shelf: dict) -> dict | None:
    title_obj = card_shelf.get("title", {})
    title = get_text(title_obj)
    if not title:
        return None

    video_id = None
    for run in title_obj.get("runs", []):
        vid = (
            run.get("navigationEndpoint", {})
            .get("watchEndpoint", {})
            .get("videoId")
        )
        if isinstance(vid, str) and vid:
            video_id = vid
            break

    if not video_id:
        video_id = (
            card_shelf.get("onTap", {})
            .get("watchEndpoint", {})
            .get("videoId")
        )

    if not video_id:
        return None

    subtitle = get_text(card_shelf.get("subtitle"))
    artist = None
    album = None
    duration = None

    if subtitle:
        parts = [p.strip() for p in subtitle.split("•") if p.strip()]
        filtered = []
        for part in parts:
            if parse_duration(part):
                duration = part
                continue
            if _is_noise_part(part):
                continue
            filtered.append(part)
        if len(filtered) >= 1:
            artist = filtered[0]
        if len(filtered) >= 2:
            album = filtered[1]

    artists = split_artists(artist, title)

    return {
        "videoId": video_id,
        "title": title,
        "artists": artists,
        "album": album,
        "duration": duration,
        "thumbnail": get_thumbnail(card_shelf),
    }

def _collect_tracks_recursive(node, results: list[dict], seen_ids: set[str]):
    if isinstance(node, dict):
        card_shelf = node.get("musicCardShelfRenderer")
        if isinstance(card_shelf, dict):
            top_track = parse_card_shelf_renderer(card_shelf)
            if top_track and top_track["videoId"] not in seen_ids:
                seen_ids.add(top_track["videoId"])
                results.append(top_track)

        renderer = node.get("musicResponsiveListItemRenderer")
        if isinstance(renderer, dict):
            track = parse_song_renderer(renderer)
            if track and track["videoId"] not in seen_ids:
                seen_ids.add(track["videoId"])
                results.append(track)
            return

        for value in node.values():
            _collect_tracks_recursive(value, results, seen_ids)

    elif isinstance(node, list):
        for item in node:
            _collect_tracks_recursive(item, results, seen_ids)

def parse_search_results(response: dict) -> list[dict]:
    results: list[dict] = []
    seen_ids: set[str] = set()

    contents = response.get("contents", {})
    _collect_tracks_recursive(contents, results, seen_ids)

    return results
