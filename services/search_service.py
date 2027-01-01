from clients.ytmusic_client import YTMusicClient
from core.logging import get_logger
from core.constants import (
    DEFAULT_SEARCH_LIMIT,
    MAX_SEARCH_LIMIT,
    DEFAULT_LANGUAGE,
    DEFAULT_COUNTRY,
    SONGS_SEARCH_PARAMS,
)
from parsers.search_parser import parse_search_results
from services.track_matcher import rank_matches

logger = get_logger(__name__)

async def search_tracks(
    title: str | None = None,
    artist: str | None = None,
    album: str | None = None,
    limit: int = DEFAULT_SEARCH_LIMIT,
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
) -> list[dict]:
    limit = max(1, min(limit, MAX_SEARCH_LIMIT))

    query_parts = [
        value
        for value in (title, artist, album)
        if value
    ]
    query = " ".join(query_parts)

    logger.info("Searching YouTube Music: %s (limit=%d)", query, limit)

    client = YTMusicClient()

    try:
        combined_results: list[dict] = []
        seen_ids: set[str] = set()

        songs_response = await client.search(
            query=query,
            hl=hl,
            gl=gl,
            params=SONGS_SEARCH_PARAMS,
        )
        for track in parse_search_results(songs_response):
            vid = track.get("videoId")
            if vid and vid not in seen_ids:
                seen_ids.add(vid)
                combined_results.append(track)

        if len(combined_results) < limit:
            general_response = await client.search(
                query=query,
                hl=hl,
                gl=gl,
            )
            for track in parse_search_results(general_response):
                vid = track.get("videoId")
                if vid and vid not in seen_ids:
                    seen_ids.add(vid)
                    combined_results.append(track)

        matched = rank_matches(
            combined_results,
            title=title,
            artist=artist,
            album=album,
            min_score=0.35,
            prefer_studio=False,
        )

        return matched[:limit]

    finally:
        await client.close()
