import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio

from bot import API_KEY, LOG_CHANNEL_ID, SUPPLIER_CHANNEL_ID, SUPPLY_REQUEST_CHANNEL_ID, BOT_COMMANDS_ID, is_channel

class TestCog(commands.Cog, name='Test Commands'):
	def __init__(self, bot):
		self.bot = bot

	@app_commands.command(name='test', description='A test command to check if the bot is running.')
	@is_channel(BOT_COMMANDS_ID)
	async def test(self, interaction: discord.Interaction):
		await interaction.response.send_message('Bot is up and running!')
		return


async def setup(bot):
	await bot.add_cog(TestCog(bot))