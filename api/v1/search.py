from fastapi import APIRouter, HTTPException, Query

from core.constants import DEFAULT_SEARCH_LIMIT, MAX_SEARCH_LIMIT, DEFAULT_LANGUAGE, DEFAULT_COUNTRY
from core.exceptions import LyricsAPIException
from core.logging import get_logger
from services.search_service import search_tracks

router = APIRouter()
logger = get_logger(__name__)

@router.get("/search")
async def search(
    title: str | None = Query(default=None),
    artist: str | None = Query(default=None),
    album: str | None = Query(default=None),
    limit: int = Query(default=DEFAULT_SEARCH_LIMIT, ge=1, le=MAX_SEARCH_LIMIT),
    hl: str = Query(default=DEFAULT_LANGUAGE),
    gl: str = Query(default=DEFAULT_COUNTRY),
):
    title = title.strip() if title else None
    artist = artist.strip() if artist else None
    album = album.strip() if album else None

    if not any((title, artist, album)):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "MISSING_QUERY",
                "message": "Please provide at least one of title, artist, or album",
            },
        )

    try:
        results = await search_tracks(
            title=title,
            artist=artist,
            album=album,
            limit=limit,
            hl=hl,
            gl=gl,
        )

        return {
            "success": True,
            "results": results,
        }

    except HTTPException:
        raise

    except LyricsAPIException as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={
                "code": exc.code,
                "message": exc.message,
            },
        ) from exc

    except Exception as exc:
        logger.exception("Unexpected error while searching tracks: %s", exc)
        raise HTTPException(
            status_code=500,
            detail={
                "code": "INTERNAL_ERROR",
                "message": "An error occurred while searching tracks",
            },
        ) from exc
