from aiogram.filters.callback_data import CallbackData


class InstituteCallback(CallbackData, prefix="inst"):
    inst_id: str


class CourseCallback(CallbackData, prefix="crs"):
    inst_id: str
    course_idx: int
    page: int = 0


class GroupCallback(CallbackData, prefix="grp"):
    inst_id: str
    course_idx: int
    group_id: str


class NavCallback(CallbackData, prefix="nav"):
    target: str
    inst_id: str = ""
    course_idx: int = 0
    page: int = 0


class RefreshScheduleCallback(CallbackData, prefix="ref"):
    inst_id: str
    course_idx: int
    group_id: str


class SaveGroupCallback(CallbackData, prefix="save"):
    inst_id: str
    course_idx: int
    group_id: str