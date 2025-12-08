import os
import discord
from discord.ext import commands
from discord import app_commands
from pathlib import Path
import itertools
import aiohttp
import asyncio

# -------------------------
# API Keys
# -------------------------
with open("API_KEYS.txt", "r") as api_f:
    API_KEYS = [line.strip() for line in api_f if line.strip()]
    api_key_cycle = itertools.cycle(API_KEYS)

# -------------------------
# IDs
# -------------------------
SUPPLY_REQUEST_CHANNEL_ID = 1446508386895007875
SUPPLIER_CHANNEL_ID = 1446924341643186316
LOG_CHANNEL_ID = 1446924442445025483
BOT_COMMANDS_ID = 1446920708327342353

# -------------------------
# Bot Token
# -------------------------
bot_token = os.environ.get("BOT_TOKEN")
if not bot_token:
    with open("BOT_TOKEN.txt", "r") as file:
        bot_token = file.read().strip()

# -------------------------
# Bot Class
# -------------------------
class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='.', intents=discord.Intents.all())
        self.session: aiohttp.ClientSession | None = None  # Shared session

    async def setup_hook(self):
        # Create shared aiohttp session
        self.session = aiohttp.ClientSession()

        # Dynamically load all cogs
        cogs_dir = Path(__file__).parent / 'Cogs'
        for path in sorted(cogs_dir.glob('*.py')):
            name = path.stem
            if name.startswith('_') or name == "SkeletonCog":
                continue
            try:
                await self.load_extension(f'Cogs.{name}')
                print(f'Loaded cog: {name}')
            except Exception as e:
                print(f'Failed to load cog {name}:', e)

        # Sync app commands (guild first if provided)
        guild_id = os.environ.get('GUILD_ID')
        try:
            if guild_id:
                guild = discord.Object(id=int(guild_id))
                await self.tree.sync(guild=guild)
                print(f'Synced command tree to guild {guild_id}')
            else:
                await self.tree.sync()
                print('Synced global command tree')
        except Exception as e:
            print('Command tree sync failed:', e)

    async def close(self):
        # Close the shared session before shutting down
        if self.session and not self.session.closed:
            await self.session.close()
        await super().close()

# -------------------------
# Bot instance
# -------------------------
client = MyBot()

# -------------------------
# Events
# -------------------------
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
    await client.process_commands(message)

# -------------------------
# Run bot
# -------------------------
if __name__ == '__main__':
    client.run(bot_token)
