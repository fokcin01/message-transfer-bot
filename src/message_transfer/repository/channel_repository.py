
from typing import TypedDict
import aiosqlite
from message_transfer.repository.database import Database


class ChannelRecord(TypedDict):
    platform: str
    channel_id: str
    guild_id: str | None
    group_id: int


class ChannelRepository:
    def __init__(self, database: Database):
        self.database = database

    def get_connection(self) -> aiosqlite.Connection:
        connection = self.database.connection

        if connection is None:
            raise RuntimeError("Database is not connected")

        return connection

    async def add_channel(
        self,
        platform: str,
        channel_id: str | int,
        guild_id: str | int | None,
        group_id: int
    ) -> bool:
        connection = self.get_connection()

        async with connection.execute(
            """
            INSERT INTO channels
                (platform, channel_id, guild_id, group_id)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(platform, channel_id) DO NOTHING
            """,
            (
                platform,
                str(channel_id),
                str(guild_id) if guild_id is not None else None,
                group_id
            )
        ) as cursor:
            inserted = cursor.rowcount > 0

        await connection.commit()
        return inserted

    async def get_channels_with_group_names(self) -> list[dict]:
        connection = self.get_connection()

        async with connection.execute(
                """
                SELECT c.platform,
                       c.channel_id,
                       c.guild_id,
                       c.group_id,
                       g.group_name
                FROM channels AS c
                         JOIN sync_groups AS g
                              ON c.group_id = g.group_id
                WHERE c.enabled = 1
                ORDER BY g.group_name, c.channel_id
                """
        ) as cursor:
            rows = await cursor.fetchall()

        return [
            {
                "platform": row[0],
                "channel_id": row[1],
                "guild_id": row[2],
                "group_id": row[3],
                "group_name": row[4]
            }
            for row in rows
        ]

    async def remove_channel(
        self,
        platform: str,
        channel_id: str | int
    ) -> bool:
        connection = self.get_connection()

        async with connection.execute(
            """
            DELETE FROM channels
            WHERE platform = ? AND channel_id = ?
            """,
            (platform, str(channel_id))
        ) as cursor:
            deleted = cursor.rowcount > 0

        await connection.commit()
        return deleted

    async def remove_channel_from_group(
        self,
        platform: str,
        channel_id: str | int,
        group_id: int
    ) -> bool:
        connection = self.get_connection()

        async with connection.execute(
            """
            DELETE FROM channels
            WHERE platform = ?
              AND channel_id = ?
              AND group_id = ?
            """,
            (platform, str(channel_id), group_id)
        ) as cursor:
            deleted = cursor.rowcount > 0

        await connection.commit()
        return deleted

    async def get_enabled_channels(self) -> list[ChannelRecord]:
        connection = self.get_connection()

        async with connection.execute(
            """
            SELECT platform, channel_id, guild_id, group_id
            FROM channels
            WHERE enabled = 1
            """
        ) as cursor:
            rows = await cursor.fetchall()

        return [
            {
                "platform": row[0],
                "channel_id": row[1],
                "guild_id": row[2],
                "group_id": row[3]
            }
            for row in rows
        ]

    async def get_channel(
        self,
        platform: str,
        channel_id: str | int
    ) -> ChannelRecord | None:
        connection = self.get_connection()

        async with connection.execute(
            """
            SELECT platform, channel_id, guild_id, group_id
            FROM channels
            WHERE platform = ? AND channel_id = ?
            LIMIT 1
            """,
            (platform, str(channel_id))
        ) as cursor:
            row = await cursor.fetchone()

        if row is None:
            return None

        return {
            "platform": row[0],
            "channel_id": row[1],
            "guild_id": row[2],
            "group_id": row[3]
        }

    async def get_channels_by_group(
        self,
        group_id: int
    ) -> list[ChannelRecord]:
        connection = self.get_connection()

        async with connection.execute(
            """
            SELECT platform, channel_id, guild_id, group_id
            FROM channels
            WHERE group_id = ? AND enabled = 1
            """,
            (group_id,)
        ) as cursor:
            rows = await cursor.fetchall()

        return [
            {
                "platform": row[0],
                "channel_id": row[1],
                "guild_id": row[2],
                "group_id": row[3]
            }
            for row in rows
        ]

    async def is_registered_channel(
        self,
        platform: str,
        channel_id: str | int
    ) -> bool:
        connection = self.get_connection()

        async with connection.execute(
            """
            SELECT 1 FROM channels
            WHERE platform = ? AND channel_id = ?
            LIMIT 1
            """,
            (platform, str(channel_id))
        ) as cursor:
            row = await cursor.fetchone()

        return row is not None
