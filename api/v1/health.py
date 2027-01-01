import time

import httpx
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from core.constants import (
    API_VERSION,
    WEB_REMIX_CLIENT,
    ANDROID_MUSIC_CLIENT,
    DEFAULT_LANGUAGE,
    DEFAULT_COUNTRY,
)
from core.innertube import create_context

router = APIRouter()

HEALTH_CHECK_TIMEOUT = 5.0

async def _check_innertube(
    client: httpx.AsyncClient,
    client_config: dict,
    endpoint: str,
    extra_payload: dict,
) -> dict:
    url = f'{client_config["origin"]}/youtubei/v1/{endpoint}'
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Origin": client_config["origin"],
        "Referer": client_config["referer"],
        "User-Agent": client_config["user_agent"],
        "X-YouTube-Client-Name": client_config["id"],
        "X-YouTube-Client-Version": client_config["version"],
        "X-Origin": client_config["origin"],
    }
    payload = {
        "context": create_context(
            client_name=client_config["name"],
            client_version=client_config["version"],
            hl=DEFAULT_LANGUAGE,
            gl=DEFAULT_COUNTRY,
        ),
        **extra_payload,
    }

    start = time.perf_counter()
    try:
        resp = await client.post(url, headers=headers, json=payload)
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        resp.raise_for_status()
        resp.json()
        return {
            "status": "ok",
            "httpStatus": resp.status_code,
            "latencyMs": latency_ms,
        }
    except Exception as exc:
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "status": "error",
            "latencyMs": latency_ms,
            "error": str(exc),
        }

@router.get("/health")
async def health():
    async with httpx.AsyncClient(timeout=httpx.Timeout(HEALTH_CHECK_TIMEOUT)) as client:
        web_check = await _check_innertube(
            client,
            WEB_REMIX_CLIENT,
            "search",
            {"query": "health"},
        )
        android_check = await _check_innertube(
            client,
            ANDROID_MUSIC_CLIENT,
            "config",
            {},
        )

    web_ok = web_check["status"] == "ok"
    android_ok = android_check["status"] == "ok"

    if web_ok and android_ok:
        overall_status = "healthy"
        http_code = 200
    elif web_ok or android_ok:
        overall_status = "degraded"
        http_code = 200
    else:
        overall_status = "unhealthy"
        http_code = 503

    body = {
        "success": overall_status != "unhealthy",
        "status": overall_status,
        "service": "YouTube Music Lyrics API",
        "version": API_VERSION,
        "locale": {
            "hl": DEFAULT_LANGUAGE,
            "gl": DEFAULT_COUNTRY,
        },
        "checks": {
            "webRemix": web_check,
            "androidMusic": android_check,
        },
    }

    return JSONResponse(status_code=http_code, content=body)
