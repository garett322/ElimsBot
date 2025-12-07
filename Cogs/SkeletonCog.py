import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio

from bot import API_KEY, LOG_CHANNEL_ID, SUPPLIER_CHANNEL_ID, SUPPLY_REQUEST_CHANNEL_ID, BOT_COMMANDS_ID, is_channel

class COG_NAME_MUST_CHANGE(commands.Cog, name="COG_NAME_MUST_CHANGE"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot


    @app_commands.command(name="example_command", description="Example placeholder command")
    @is_channel(BOT_COMMANDS_ID)
    async def example(self, interaction: discord.Interaction):
        await interaction.response.send_message('Example command placeholder.')
        

async def setup(bot: commands.Bot):
    await bot.add_cog(COG_NAME_MUST_CHANGE(bot))