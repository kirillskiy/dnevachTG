import asyncio
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup

from bot.parser.cache import TTLCache
from bot.parser.client import IstuHttpClient
from bot.parser.models import DaySchedule, Group, Institute, Lesson, WeekSchedule

DAYS_OF_WEEK = (
    "понедельник",
    "вторник",
    "среда",
    "четверг",
    "пятница",
    "суббота",
    "воскресенье",
)
TIME_RE = re.compile(r"^\d{1,2}:\d{2}$")
GROUP_NAME_RE = re.compile(r"^[А-ЯЁ]{2,6}[а-яё]?-\d{2}-\d+")
LESSON_TYPES = ("лекция", "практика", "лабораторная работа", "семинар", "зачет", "экзамен")


class IstuScheduleParser:
    BASE_URL = "https://www.istu.edu"
    SCHEDULE_URL = "https://www.istu.edu/raspisanie"

    def __init__(
        self,
        client: IstuHttpClient | None = None,
        cache: TTLCache | None = None,
    ) -> None:
        self.client = client or IstuHttpClient()
        self.cache = cache or TTLCache(default_ttl=600)

    async def get_institutes(self) -> list[Institute]:
        cached = self.cache.get("institutes")
        if cached is not None:
            return cached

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

        self.cache.set("institutes", institutes, ttl=21600)
        return institutes

    async def get_groups(self, institute_url: str) -> dict[str, list[Group]]:
        """Возвращает словарь вида {'1 курс': [Group(...), ...], ...}."""
        cache_key = f"groups:{institute_url}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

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

        self.cache.set(cache_key, courses, ttl=21600)
        return courses

    async def find_groups(self, query: str, limit: int = 12) -> list[tuple[str, int, Group]]:
        """Ищет группы по подстроке названия среди всех институтов."""
        needle = query.strip().lower()
        if not needle:
            return []

        institutes = await self.get_institutes()
        tasks = [self.get_groups(inst.url) for inst in institutes]
        all_courses = await asyncio.gather(*tasks, return_exceptions=True)

        matches: list[tuple[str, int, Group]] = []
        for inst, courses in zip(institutes, all_courses):
            if isinstance(courses, Exception):
                continue
            for course_idx, groups in enumerate(courses.values()):
                for group in groups:
                    if needle in group.name.lower():
                        matches.append((inst.id, course_idx, group))
                        if len(matches) >= limit:
                            return matches

        return matches

    async def get_schedule(self, group_id: str, force_refresh: bool = False) -> WeekSchedule:
        """Парсит расписание на неделю для группы по её ID."""
        cache_key = f"schedule:{group_id}"
        if not force_refresh:
            cached = self.cache.get(cache_key)
            if cached is not None:
                return cached

        url = f"{self.SCHEDULE_URL}/grup/{group_id}"
        html = await self.client.fetch_html(url)
        soup = BeautifulSoup(html, "lxml")

        h1 = soup.find("h1")
        group_name = h1.get_text(" ", strip=True).replace("Группа ", "") if h1 else group_id

        full_text = soup.get_text("\n", strip=True).replace("\xa0", " ")
        dates = re.findall(r"\d{2}\.\d{2}\.\d{4}", full_text)
        period = f"{dates[0]} — {dates[1]}" if len(dates) >= 2 else ""

        parity_match = re.search(r"Показана неделя:\s*(\S+)", full_text, re.IGNORECASE)
        week_parity = parity_match.group(1).lower() if parity_match else ""

        days: list[DaySchedule] = []
        current_day: DaySchedule | None = None

        lines = [line.strip() for line in full_text.splitlines() if line.strip()]
        i = 0
        while i < len(lines):
            line = lines[i]
            lower_line = line.lower()

            if any(lower_line.startswith(day) for day in DAYS_OF_WEEK):
                current_day = DaySchedule(date_title=line)
                days.append(current_day)
                i += 1
                continue

            if current_day is not None and TIME_RE.match(line):
                lesson_time = line
                subject = lines[i + 1] if i + 1 < len(lines) else ""
                lesson_type = ""
                teacher = ""
                subgroup = ""
                room = ""

                j = i + 2
                while j < len(lines):
                    nxt = lines[j]
                    nxt_low = nxt.lower()
                    if TIME_RE.match(nxt) or any(nxt_low.startswith(d) for d in DAYS_OF_WEEK):
                        break

                    if nxt_low in LESSON_TYPES and not lesson_type:
                        lesson_type = nxt
                    elif "подгруппа" in nxt_low:
                        subgroup = nxt
                    elif GROUP_NAME_RE.match(nxt):
                        pass
                    elif re.match(r"^[А-ЯA-ZЁ]-\d+", nxt) or "спорт" in nxt_low or "ауд" in nxt_low:
                        room = nxt
                    elif not teacher and re.search(r"[А-ЯЁ][а-яё]+\s+[А-ЯЁ]\.", nxt):
                        teacher = nxt
                    elif not room and len(nxt) <= 12:
                        room = nxt
                    j += 1

                current_day.lessons.append(
                    Lesson(
                        time=lesson_time,
                        subject=subject,
                        lesson_type=lesson_type,
                        teacher=teacher,
                        subgroup=subgroup,
                        room=room,
                    )
                )
                i = j
                continue

            i += 1

        schedule = WeekSchedule(
            group_name=group_name,
            period=period,
            week_parity=week_parity,
            days=days,
        )
        self.cache.set(cache_key, schedule, ttl=600)
        return schedule