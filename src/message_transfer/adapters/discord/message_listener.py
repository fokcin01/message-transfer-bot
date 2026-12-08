import discord
from discord.ext import commands

from message_transfer.adapters.discord.message_mapper import map_message


class DiscordMessageListener(commands.Cog):
    def __init__(self, message_service):
        self.message_service = message_service


    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):

        print(
            f"[DISCORD EVENT] "
            f"author={message.author} "
            f"bot={message.author.bot} "
            f"webhook={message.webhook_id} "
            f"channel={message.channel.id} "
            f"content={message.content!r}",
            flush=True
        )

        if message.author.bot:
            return
        if message.guild is None:
            return
        if message.webhook_id is not None:
            return

        mapped_message = map_message(message)

        print("ServerID: ", message.guild.id, "ChannelID: " , message.channel.id,"User name: ", message.author.name,
               "UserID: ", message.author.id, "Message: ", message.content)

        await self.message_service.process_message(mapped_message)

