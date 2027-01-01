import httpx

from core.constants import (
    WEB_REMIX_CLIENT,
    ANDROID_MUSIC_CLIENT,
    DEFAULT_LANGUAGE,
    DEFAULT_COUNTRY,
    REQUEST_TIMEOUT,
)
from core.exceptions import InnerTubeError
from core.innertube import (
    create_search_payload,
    create_next_payload,
    create_browse_payload,
)


class YTMusicClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(REQUEST_TIMEOUT),
        )

    async def close(self):
        await self.client.aclose()

    def _build_headers(self, client_config: dict) -> dict:
        return {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Origin": client_config["origin"],
            "Referer": client_config["referer"],
            "User-Agent": client_config["user_agent"],
            "X-YouTube-Client-Name": client_config["id"],
            "X-YouTube-Client-Version": client_config["version"],
            "X-Origin": client_config["origin"],
        }

    async def _post(
        self,
        client_config: dict,
        endpoint: str,
        payload: dict,
    ) -> dict:
        url = f'{client_config["origin"]}/youtubei/v1/{endpoint}'
        headers = self._build_headers(client_config)

        try:
            response = await self.client.post(
                url,
                headers=headers,
                json=payload,
            )

            response.raise_for_status()

            return response.json()

        except httpx.HTTPStatusError as exc:
            raise InnerTubeError(
                message=(
                    "YouTube Music responded with HTTP "
                    f"{exc.response.status_code}"
                ),
                status_code=502,
            ) from exc

        except httpx.RequestError as exc:
            raise InnerTubeError(
                message="Unable to connect to YouTube Music",
                status_code=502,
            ) from exc

        except ValueError as exc:
            raise InnerTubeError(
                message="Invalid response received from YouTube Music",
                status_code=502,
            ) from exc

    async def search(
        self,
        query: str,
        hl: str = DEFAULT_LANGUAGE,
        gl: str = DEFAULT_COUNTRY,
        params: str | None = None,
    ) -> dict:
        payload = create_search_payload(
            query=query,
            hl=hl,
            gl=gl,
            params=params,
        )

        return await self._post(
            client_config=WEB_REMIX_CLIENT,
            endpoint="search",
            payload=payload,
        )

    async def next(
        self,
        video_id: str,
        hl: str = DEFAULT_LANGUAGE,
        gl: str = DEFAULT_COUNTRY,
    ) -> dict:
        payload = create_next_payload(
            video_id=video_id,
            hl=hl,
            gl=gl,
        )

        return await self._post(
            client_config=WEB_REMIX_CLIENT,
            endpoint="next",
            payload=payload,
        )

    async def browse(
        self,
        browse_id: str,
        params: str | None = None,
        hl: str = DEFAULT_LANGUAGE,
        gl: str = DEFAULT_COUNTRY,
    ) -> dict:
        payload = create_browse_payload(
            browse_id=browse_id,
            params=params,
            hl=hl,
            gl=gl,
        )

        return await self._post(
            client_config=ANDROID_MUSIC_CLIENT,
            endpoint="browse",
            payload=payload,
        )
