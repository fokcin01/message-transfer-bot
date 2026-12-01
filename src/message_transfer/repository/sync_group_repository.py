
import aiosqlite

from message_transfer.repository.database import Database


class SyncGroupRepository:
    def __init__(self, database: Database):
        self.database = database

    def get_connection(self) -> aiosqlite.Connection:
        connection = self.database.connection

        if connection is None:
            raise RuntimeError("Database is not connected")

        return connection

    async def get_group_by_name(self, group_name: str) -> int | None:
        connection = self.get_connection()

        async with connection.execute(
            """
            SELECT group_id
            FROM sync_groups
            WHERE group_name = ?
            LIMIT 1
            """,
            (group_name,)
        ) as cursor:
            row = await cursor.fetchone()

        return row[0] if row is not None else None

    async def create_group(self, group_name: str) -> bool:
        connection = self.get_connection()

        async with connection.execute(
            """
            INSERT INTO sync_groups (group_name)
            VALUES (?)
            ON CONFLICT(group_name) DO NOTHING
            """,
            (group_name,)
        ) as cursor:
            created = cursor.rowcount > 0

        await connection.commit()
        return created
