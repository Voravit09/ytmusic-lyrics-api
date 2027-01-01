import re

from clients.ytmusic_client import YTMusicClient
from core.constants import SONGS_SEARCH_PARAMS
from core.exceptions import (
    LyricsAPIException,
    TrackNotFoundError,
    LyricsNotFoundError,
    InvalidFormatError,
)
from core.logging import get_logger
from parsers.search_parser import parse_search_results
from parsers.lyrics_parser import (
    extract_lyrics_endpoint,
    extract_track_metadata_from_next,
    parse_lyrics,
)
from services.track_matcher import rank_matches
from utils.text import split_artists
from formatters.json_formatter import format_json
from formatters.lrc_formatter import format_lrc
from formatters.txt_formatter import format_txt

logger = get_logger(__name__)

VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")
MAX_LYRICS_CANDIDATES = 5

def _build_track_info(
    video_id: str,
    lyrics_data: dict,
    search_track: dict | None,
    next_meta: dict,
) -> dict:
    title = (
        lyrics_data.get("title")
        or (search_track.get("title") if search_track else None)
        or next_meta.get("title")
    )
    artist = (
        lyrics_data.get("artist")
        or (search_track.get("artist") if search_track else None)
        or next_meta.get("artist")
    )
    album = (
        lyrics_data.get("album")
        or (search_track.get("album") if search_track else None)
        or next_meta.get("album")
    )

    if artist:
        artists = split_artists(artist, title)
    elif search_track and search_track.get("artists"):
        artists = list(search_track["artists"])
    elif next_meta.get("artists"):
        artists = list(next_meta["artists"])
    else:
        artists = split_artists(None, title)

    return {
        "videoId": video_id,
        "title": title,
        "artists": artists,
        "album": album,
    }

async def _fetch_lyrics_for_video_id(
    client: YTMusicClient,
    video_id: str,
) -> tuple[dict | None, dict]:
    """
    Fetch /next metadata and /browse lyrics for a single videoId.
    Returns (lyrics_data, next_metadata).
    """
    logger.info("Getting lyrics endpoint: %s", video_id)
    next_response = await client.next(video_id)
    next_meta = extract_track_metadata_from_next(next_response, video_id)

    endpoint = extract_lyrics_endpoint(next_response)
    if not endpoint:
        return None, next_meta

    browse_id = endpoint.get("browseId")
    params = endpoint.get("params")
    if not browse_id:
        return None, next_meta

    logger.info("Requesting ANDROID_MUSIC browseId: %s", browse_id)
    browse_response = await client.browse(
        browse_id=browse_id,
        params=params,
    )
    lyrics_data = parse_lyrics(browse_response)
    return lyrics_data, next_meta

async def get_lyrics(
    video_id: str | None = None,
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    output_format: str = "default",
):
    allowed_formats = {"default", "json", "lrc", "plain"}

    if output_format not in allowed_formats:
        raise InvalidFormatError()

    if video_id and not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise LyricsAPIException(
            message="Invalid YouTube Video ID format",
            code="INVALID_VIDEO_ID",
            status_code=400,
        )

    client = YTMusicClient()

    try:
        if video_id:
            lyrics_data, next_meta = await _fetch_lyrics_for_video_id(client, video_id)
            if not lyrics_data:
                raise LyricsNotFoundError()

            track_info = _build_track_info(video_id, lyrics_data, None, next_meta)

        else:
            query_parts = [v for v in (title, artist, album) if v]
            if not query_parts:
                raise TrackNotFoundError()

            query = " ".join(query_parts)
            logger.info("Searching track for lyrics: %s", query)

            candidates: list[dict] = []
            seen_ids: set[str] = set()

            songs_response = await client.search(
                query=query,
                params=SONGS_SEARCH_PARAMS,
            )
            for item in parse_search_results(songs_response):
                vid = item.get("videoId")
                if vid and vid not in seen_ids:
                    seen_ids.add(vid)
                    candidates.append(item)

            if not candidates:
                general_response = await client.search(query=query)
                for item in parse_search_results(general_response):
                    vid = item.get("videoId")
                    if vid and vid not in seen_ids:
                        seen_ids.add(vid)
                        candidates.append(item)

            ranked = rank_matches(
                candidates,
                title=title,
                artist=artist,
                album=album,
                min_score=0.35,
                prefer_studio=True,
            )

            if not ranked:
                raise TrackNotFoundError()

            best_plain: tuple[str, dict, dict, dict] | None = None
            chosen: tuple[str, dict, dict, dict] | None = None

            for candidate in ranked[:MAX_LYRICS_CANDIDATES]:
                cand_vid = candidate["videoId"]
                lyrics_data, next_meta = await _fetch_lyrics_for_video_id(client, cand_vid)
                if not lyrics_data:
                    continue

                if lyrics_data.get("synced"):
                    chosen = (cand_vid, lyrics_data, candidate, next_meta)
                    break

                if best_plain is None:
                    best_plain = (cand_vid, lyrics_data, candidate, next_meta)

            if chosen is None:
                chosen = best_plain

            if chosen is None:
                raise LyricsNotFoundError()

            chosen_vid, lyrics_data, chosen_track, next_meta = chosen
            track_info = _build_track_info(chosen_vid, lyrics_data, chosen_track, next_meta)

        if output_format == "json":
            return format_json(track_info, lyrics_data)

        if output_format == "lrc":
            return format_lrc(lyrics_data)

        if output_format == "plain":
            return format_txt(lyrics_data)

        return {
            "success": True,
            "track": track_info,
            "lyrics": {
                "lrc": format_lrc(lyrics_data),
                "plain": format_txt(lyrics_data),
            },
        }

    finally:
        await client.close()
