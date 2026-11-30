import discord
from discord.ext import commands

class DiscordMessageListener(commands.Cog):
    def __init__(self, message_service):
        self.message_service = message_service


    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return
        if message.guild is None:
            return

        print("ServerID: ", message.guild.id, "ChannelID: " , message.channel.id,"User name: ", message.author.name,
               "UserID: ", message.author.id, "Message: ", message.content)

        await self.message_service.process_message(message.channel.id, message.content)

