from urllib.parse import urljoin
from bs4 import BeautifulSoup

from bot.parser.client import IstuHttpClient
from bot.parser.models import Institute


class IstuScheduleParser:
    BASE_URL = "https://www.istu.edu"
    SCHEDULE_URL = "https://www.istu.edu/raspisanie"

    def __init__(self, client: IstuHttpClient | None = None) -> None:
        self.client = client or IstuHttpClient()

    async def get_institutes(self) -> list[Institute]:
        html = await self.client.fetch_html(self.SCHEDULE_URL)
        soup = BeautifulSoup(html, "lxml")

        institutes: list[Institute] = []
        seen_urls: set[str] = set()

        for link in soup.select("a[href]"):
            href = str(link.get("href", "")).strip()
            name = link.get_text(" ", strip=True)

            if not name or not href:
                continue
            if "/raspisanie/" not in href or "/grup/" in href:
                continue

            full_url = urljoin(self.BASE_URL, href).rstrip("/")
            if full_url == self.SCHEDULE_URL or full_url in seen_urls:
                continue

            if any(
                keyword in name.lower()
                for keyword in ("институт", "аспирантура", "департамент", "факультет")
            ):
                seen_urls.add(full_url)
                inst_id = full_url.split("/")[-1]
                institutes.append(Institute(id=inst_id, name=name, url=full_url))

        return institutes