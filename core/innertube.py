from core.constants import (
    WEB_REMIX_CLIENT_NAME,
    WEB_REMIX_CLIENT_VERSION,
    ANDROID_MUSIC_CLIENT_NAME,
    ANDROID_MUSIC_CLIENT_VERSION,
    DEFAULT_LANGUAGE,
    DEFAULT_COUNTRY,
)


def create_context(
    client_name: str,
    client_version: str,
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
) -> dict:
    return {
        "client": {
            "clientName": client_name,
            "clientVersion": client_version,
            "hl": hl,
            "gl": gl,
        }
    }


def create_web_remix_context(
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
) -> dict:
    return create_context(
        client_name=WEB_REMIX_CLIENT_NAME,
        client_version=WEB_REMIX_CLIENT_VERSION,
        hl=hl,
        gl=gl,
    )


def create_android_music_context(
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
) -> dict:
    return create_context(
        client_name=ANDROID_MUSIC_CLIENT_NAME,
        client_version=ANDROID_MUSIC_CLIENT_VERSION,
        hl=hl,
        gl=gl,
    )


def create_search_payload(
    query: str,
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
    params: str | None = None,
) -> dict:
    payload = {
        "context": create_web_remix_context(hl, gl),
        "query": query,
    }
    if params:
        payload["params"] = params
    return payload


def create_next_payload(
    video_id: str,
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
) -> dict:
    return {
        "context": create_web_remix_context(hl, gl),
        "videoId": video_id,
    }


def create_browse_payload(
    browse_id: str,
    params: str | None = None,
    hl: str = DEFAULT_LANGUAGE,
    gl: str = DEFAULT_COUNTRY,
) -> dict:
    payload = {
        "context": create_android_music_context(hl, gl),
        "browseId": browse_id,
    }

    if params:
        payload["params"] = params

    return payload
