from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.v1.router import router as v1_router

app = FastAPI(
    title="YouTube Music Lyrics API",
    description=(
        "REST API for searching YouTube Music tracks "
        "and retrieving synchronized or plain lyrics."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/", tags=["Root"])
async def root():
    return {
        "success": True,
        "name": "YouTube Music Lyrics API",
        "version": "1.0.0",
        "docs": "/docs",
        "api": "/api/v1",
    }


app.include_router(v1_router, prefix="/api/v1")