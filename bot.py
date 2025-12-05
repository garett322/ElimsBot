import os
import discord
from discord.ext import commands

intents = discord.Intents.all()
client = commands.Bot(command_prefix=".", intents=intents)


# Read bot token
with open("BOT_TOKEN.txt", "r") as file:
    bot_token = file.read().strip()



# Load Cogs on startup
async def load_extensions():
    await client.load_extension("Cogs.TestCog")
    await client.load_extension("Cogs.ErrorCog")
    await client.load_extension("Cogs.UnloadCog")
    await client.load_extension("Cogs.ElimMemberTracker")


class MyBot(commands.Bot):
    async def setup_hook(self):
        await load_extensions()


client = MyBot(command_prefix=".", intents=intents)


# Events
@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


@client.event
async def on_message(message: discord.Message):

    if message.author == client.user:
        return

    if not message.content.startswith("."):
        return

    if message.channel.name != "bot-commands":
        return

    print(f"{message.author.name} used the command: {message.content}")

    # Required so commands still run
    await client.process_commands(message)


# Run Bot
client.run(bot_token)
