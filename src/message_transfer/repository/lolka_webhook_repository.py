import aiosqlite


class LolkaWebhookRepository:
    def __init__(self, database_path: str) -> None:
        self.database_path = database_path

    async def initialize(self) -> None:
        async with aiosqlite.connect(self.database_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS lolka_webhooks (
                    channel_id TEXT PRIMARY KEY,
                    webhook_id TEXT NOT NULL,
                    webhook_token TEXT NOT NULL
                )
                """
            )
            await db.commit()

    async def get(self, channel_id: int) -> tuple[int, str] | None:
        async with aiosqlite.connect(self.database_path) as db:
            async with db.execute(
                "SELECT webhook_id, webhook_token FROM lolka_webhooks "
                "WHERE channel_id = ?",
                (str(channel_id),),
            ) as cursor:
                row = await cursor.fetchone()
        return (int(row[0]), str(row[1])) if row is not None else None

    async def save(self, channel_id: int, webhook_id: int, webhook_token: str) -> None:
        async with aiosqlite.connect(self.database_path) as db:
            await db.execute(
                """
                INSERT INTO lolka_webhooks (channel_id, webhook_id, webhook_token)
                VALUES (?, ?, ?)
                ON CONFLICT(channel_id) DO UPDATE SET
                    webhook_id = excluded.webhook_id,
                    webhook_token = excluded.webhook_token
                """,
                (str(channel_id), str(webhook_id), webhook_token),
            )
            await db.commit()

    async def delete_if_matches(self, channel_id: int, webhook_id: int) -> None:
        async with aiosqlite.connect(self.database_path) as db:
            await db.execute(
                "DELETE FROM lolka_webhooks WHERE channel_id = ? "
                "AND webhook_id = ?",
                (str(channel_id), str(webhook_id)),
            )
            await db.commit()
