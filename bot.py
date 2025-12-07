import os
import discord
from discord.ext import commands
from discord import app_commands
from pathlib import Path

API_KEY = 'xQ2mqyCTouHeGI57'

SUPPLY_REQUEST_CHANNEL_ID = 1446924219085750363
SUPPLIER_CHANNEL_ID = 1446924341643186316
LOG_CHANNEL_ID = 1446924442445025483
BOT_COMMANDS_ID = 1446920708327342353

# Read bot token (file fallback to env var)
bot_token = os.environ.get("BOT_TOKEN")
if not bot_token:
    with open("BOT_TOKEN.txt", "r") as file:
        bot_token = file.read().strip()

def is_channel(channel_id: int):
    def predicate(interaction: discord.Interaction) -> bool:
        return interaction.channel.id == channel_id
    return app_commands.check(predicate)








class MyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='.', intents=discord.Intents.all())

    async def setup_hook(self):
        # Dynamically load all python modules in Cogs/ as extensions
        cogs_dir = Path(__file__).parent / 'Cogs'
        for path in sorted(cogs_dir.glob('*.py')):
            name = path.stem
            if name.startswith('_'):
                continue
            if name == "SkeletonCog":
                continue
            else:
                try:
                    await self.load_extension(f'Cogs.{name}')
                    print(f'Loaded cog: {name}')
                except Exception as e:
                    print(f'Failed to load cog {name}:', e)

        # Sync app command tree. For faster development use GUILD_ID env var to sync to a single guild.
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
            # Non-fatal: log and continue
            print('Command tree sync failed:', e)
            
"""
        # Global check: only allow app commands to run in the `bot-commands` channel
        async def _channel_check(interaction: discord.Interaction) -> bool:
            # Allow the bot owner to run commands anywhere
            try:
                if await self.is_owner(interaction.user):
                    return True
            except Exception:
                pass

            # interaction.channel may be None in some contexts; require a guild channel named 'bot-commands'
            channel = interaction.channel
            if channel is None:
                return False
            # Some channel types (DMChannel) don't have `name` attribute
            if getattr(channel, 'name', None) == 'bot-commands':
                return True
            return False

        # Apply the check to every currently-registered app command
        for cmd in list(self.tree.walk_commands()):
            try:
                cmd.check(_channel_check)
            except Exception:
                # Some commands may not accept checks; ignore failures
                pass


"""

client = MyBot()


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


@client.event
async def on_message(message: discord.Message):
    # Preserve existing message gating for legacy prefix commands (if any remain).
    if message.author == client.user:
        return

    if not message.content.startswith("."):
        return

    if message.channel.name != "bot-commands":
        return

    print(f"{message.author.name} used the command: {message.content}")

    # Required so commands still run
    await client.process_commands(message)


if __name__ == '__main__':
    client.run(bot_token)
