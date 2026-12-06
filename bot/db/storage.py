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
                    course_idx INTEGER NOT NULL,
                    notify_enabled INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            # Миграция для уже существующей БД без колонки notify_enabled
            try:
                await db.execute(
                    "ALTER TABLE users ADD COLUMN notify_enabled INTEGER NOT NULL DEFAULT 0"
                )
            except aiosqlite.OperationalError:
                pass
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
                """
                SELECT group_id, group_name, inst_id, course_idx, notify_enabled
                FROM users
                WHERE user_id = ?
                """,
                (user_id,),
            ) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None

    async def toggle_notifications(self, user_id: int) -> bool | None:
        """Переключает уведомления пользователя. Возвращает новый статус или None, если группы нет."""
        user = await self.get_user_group(user_id)
        if user is None:
            return None

        new_state = 0 if user["notify_enabled"] else 1
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE users SET notify_enabled = ? WHERE user_id = ?",
                (new_state, user_id),
            )
            await db.commit()
        return bool(new_state)

    async def get_subscribed_users(self) -> list[dict]:
        """Возвращает список всех пользователей с включённой утренней рассылкой."""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT user_id, group_id, group_name FROM users WHERE notify_enabled = 1"
            ) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]