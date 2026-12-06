import logging
import aiohttp

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9",
}


class IstuHttpClient:
    def __init__(self, timeout: int = 15) -> None:
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def fetch_html(self, url: str) -> str:
        logger.debug("Запрос страницы: %s", url)
        async with aiohttp.ClientSession(
            headers=DEFAULT_HEADERS,
            timeout=self._timeout,
        ) as session:
            async with session.get(url) as response:
                response.raise_for_status()
                return await response.text()