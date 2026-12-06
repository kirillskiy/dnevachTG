import aiosqlite


class Database:
    def __init__(self, db_path: str = "bot_data.db") -> None:
        self.db_path = db_path

    async def init(self) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    group_id TEXT NOT NULL,
                    group_name TEXT NOT NULL,
                    inst_id TEXT NOT NULL,
                    course_idx INTEGER NOT NULL
                )
                """
            )
            await db.commit()

    async def save_user_group(
        self,
        user_id: int,
        group_id: str,
        group_name: str,
        inst_id: str,
        course_idx: int,
    ) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, group_id, group_name, inst_id, course_idx)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    group_id = excluded.group_id,
                    group_name = excluded.group_name,
                    inst_id = excluded.inst_id,
                    course_idx = excluded.course_idx
                """,
                (user_id, group_id, group_name, inst_id, course_idx),
            )
            await db.commit()

    async def get_user_group(self, user_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT group_id, group_name, inst_id, course_idx FROM users WHERE user_id = ?",
                (user_id,),
            ) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None