
from pathlib import Path
import aiosqlite


class Database:
    def __init__(self, database_path: str):
        self.database_path = database_path
        self.connection: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        Path(self.database_path).parent.mkdir(parents=True,exist_ok=True)

        self.connection = await aiosqlite.connect(self.database_path)

        await self.connection.execute("PRAGMA foreign_keys = ON")

    async def initialize(self) -> None:
        if self.connection is None:
            raise RuntimeError("Database is not connected")

        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS sync_groups (
                group_id INTEGER PRIMARY KEY,
                group_name TEXT NOT NULL UNIQUE
            )
        """)

        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS channels (
                id INTEGER PRIMARY KEY,
                platform TEXT NOT NULL,
                channel_id TEXT NOT NULL,
                guild_id TEXT,
                enabled INTEGER NOT NULL DEFAULT 1,
                group_id INTEGER NOT NULL REFERENCES sync_groups(group_id),
                UNIQUE(platform, channel_id)
            )
        """)

        await self.connection.commit()

    async def close(self) -> None:
        if self.connection is not None:
            await self.connection.close()
            self.connection = None
