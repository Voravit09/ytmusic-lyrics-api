from fastapi import APIRouter

from api.v1 import search, lyrics, health

router = APIRouter()

router.include_router(
    search.router,
    tags=["Search"],
)

router.include_router(
    lyrics.router,
    tags=["Lyrics"],
)

router.include_router(
    health.router,
    tags=["Health"],
)
