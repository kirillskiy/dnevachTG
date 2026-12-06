from urllib.parse import urljoin
from bs4 import BeautifulSoup

from bot.parser.client import IstuHttpClient
from bot.parser.models import Group, Institute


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

    async def get_groups(self, institute_url: str) -> dict[str, list[Group]]:
        """Возвращает словарь вида {'1 курс': [Group(...), ...], ...}."""
        html = await self.client.fetch_html(institute_url)
        soup = BeautifulSoup(html, "lxml")

        courses: dict[str, list[Group]] = {}
        seen_ids: set[str] = set()

        for link in soup.select('a[href*="/raspisanie/grup/"]'):
            href = str(link.get("href", "")).strip()
            name = link.get_text(" ", strip=True)
            if not name or not href:
                continue

            full_url = urljoin(self.BASE_URL, href).rstrip("/")
            group_id = full_url.split("/")[-1]
            if group_id in seen_ids:
                continue
            seen_ids.add(group_id)

            # Ищем ближайший заголовок курса (например, "1 курс", "2 курс")
            course_name = "Группы"
            prev_heading = link.find_previous(
                string=lambda text: bool(text and "курс" in text.lower())
            )
            if prev_heading:
                course_name = prev_heading.strip()

            group = Group(
                id=group_id,
                name=name,
                course=course_name,
                url=full_url,
            )
            courses.setdefault(course_name, []).append(group)

        return courses