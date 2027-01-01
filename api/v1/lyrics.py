from fastapi import APIRouter, HTTPException, Query

from core.constants import DEFAULT_LANGUAGE, DEFAULT_COUNTRY
from core.exceptions import LyricsAPIException
from core.logging import get_logger
from services.lyrics_service import get_lyrics


router = APIRouter()
logger = get_logger(__name__)


@router.get("/lyrics")
async def lyrics(
    videoId: str | None = Query(default=None),
    title: str | None = Query(default=None),
    artist: str | None = Query(default=None),
    album: str | None = Query(default=None),
    format: str = Query(default="default"),
    hl: str = Query(default=DEFAULT_LANGUAGE),
    gl: str = Query(default=DEFAULT_COUNTRY),
):
    videoId = videoId.strip() if videoId else None
    title = title.strip() if title else None
    artist = artist.strip() if artist else None
    album = album.strip() if album else None
    format = format.strip().lower()
    hl = hl.strip() or DEFAULT_LANGUAGE
    gl = gl.strip() or DEFAULT_COUNTRY

    allowed_formats = {"default", "json", "lrc", "plain"}

    if format not in allowed_formats:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "INVALID_FORMAT",
                "message": "Only default, json, lrc, and plain formats are supported",
            },
        )

    if not videoId and not any((title, artist, album)):
        raise HTTPException(
            status_code=400,
            detail={
                "code": "MISSING_QUERY",
                "message": "Please provide videoId, title, artist, or album",
            },
        )

    try:
        result = await get_lyrics(
            video_id=videoId,
            title=title,
            artist=artist,
            album=album,
            output_format=format,
            hl=hl,
            gl=gl,
        )

        return result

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
        logger.exception("Unexpected error while fetching lyrics: %s", exc)
        raise HTTPException(
            status_code=500,
            detail={
                "code": "INTERNAL_ERROR",
                "message": "An error occurred while fetching lyrics",
            },
        ) from exc
