from dataclasses import dataclass, field


@dataclass(frozen=True)
class Institute:
    id: str
    name: str
    url: str


@dataclass(frozen=True)
class Group:
    id: str
    name: str
    course: str
    url: str


@dataclass(frozen=True)
class Lesson:
    time: str
    subject: str
    lesson_type: str = ""
    teacher: str = ""
    subgroup: str = ""
    room: str = ""


@dataclass
class DaySchedule:
    date_title: str
    lessons: list[Lesson] = field(default_factory=list)


@dataclass
class WeekSchedule:
    group_name: str
    period: str = ""
    week_parity: str = ""
    days: list[DaySchedule] = field(default_factory=list)