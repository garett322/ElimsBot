import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio

from Helpers.Checks import is_channel, owner_only
from bot import BOT_COMMANDS_ID, api_key_cycle

class TestCog(commands.Cog, name='Test Commands'):
	def __init__(self, bot):
		self.bot = bot

	@app_commands.command(name='test', description='A test command to check if the bot is running.')
	@is_channel(BOT_COMMANDS_ID)
	async def test(self, interaction: discord.Interaction):
		await interaction.response.send_message('Bot is up and running!')
		return
"""
	@app_commands.command(name='apitest', description='A test command to check if the api round robin algorithm is working.')
	@owner_only()
	@is_channel(BOT_COMMANDS_ID)
	async def apitest(self, interaction: discord.Interaction):
		await interaction.response.send_message(f'API Key in use: {next(api_key_cycle)}', ephemeral=True)
		return
"""


async def setup(bot):
	await bot.add_cog(TestCog(bot))