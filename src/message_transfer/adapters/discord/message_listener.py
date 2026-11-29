import discord
from discord.ext import commands

class DiscordMessageListener(commands.Cog):
  #  def __init__(self, message_service):
      #  self.message_service = message_service


    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
           print("Bot`s message: ", message.content)
           return
        elif message.guild is None:
            print("That is a personal message", "ChannelID: ", message.channel.id, "User name: ", message.author.name,
                  "UserID: ", message.author.id, "Message: ", message.content)
        else:
           print("ServerID: ", message.guild.id, "ChannelID: " , message.channel.id,"User name: ", message.author.name,
                 "UserID: ", message.author.id, "Message: ", message.content)