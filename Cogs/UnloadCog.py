import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio
from pathlib import Path

from Helpers.Checks import is_channel, owner_only
from bot import BOT_COMMANDS_ID



async def cog_name_autocomplete(interaction: discord.Interaction, current: str):
	"""Autocomplete callback that lists python modules in the Cogs/ folder."""
	cogs_dir = Path(__file__).parent
	candidates = []
	for p in sorted(cogs_dir.glob('*.py')):
		if p.name.startswith('_'):
			continue
		name = p.stem
		if current.lower() in name.lower():
			candidates.append(app_commands.Choice(name=name, value=name))
		if len(candidates) >= 25:
			break
	return candidates


class UnloadCog(commands.Cog, name="Cog Manager"):
	def __init__(self, bot):
		self.bot = bot



	CogManager = app_commands.Group(name="cog", description="Cog Management Suite")



	@CogManager.command(name='list', description='Lists loaded cogs')
	@owner_only()
	@is_channel(BOT_COMMANDS_ID)
	async def list(self, interaction: discord.Interaction):
		# Show loaded extensions
		loaded = list(self.bot.extensions.keys())
		if not loaded:
			await interaction.response.send_message('No cogs loaded.')
			return
		await interaction.response.send_message(', '.join(loaded))

	@app_commands.autocomplete(cog_name=cog_name_autocomplete)
	@CogManager.command(name='load', description='Enables/loads a cog by module name (Cogs.<Name>)')
	@owner_only()
	@is_channel(BOT_COMMANDS_ID)
	async def load(self, interaction: discord.Interaction, cog_name: str):
		try:
			await self.bot.load_extension(f'Cogs.{cog_name}')
		except commands.ExtensionAlreadyLoaded:
			await interaction.response.send_message(f'{cog_name} is already loaded')
		except commands.ExtensionNotFound:
			await interaction.response.send_message('Cog not found')
		else:
			await interaction.response.send_message(f'{cog_name} has been loaded')

	@app_commands.autocomplete(cog_name=cog_name_autocomplete)
	@CogManager.command(name='unload', description='Disables/unloads a cog by module name (Cogs.<Name>)')
	@owner_only()
	@is_channel(BOT_COMMANDS_ID)
	async def unload(self, interaction: discord.Interaction, cog_name: str):
		try:
			await self.bot.unload_extension(f'Cogs.{cog_name}')
		except commands.ExtensionNotLoaded:
			await interaction.response.send_message(f'{cog_name} is already unloaded')
		except commands.ExtensionNotFound:
			await interaction.response.send_message('Cog not found')
		else:
			await interaction.response.send_message(f'{cog_name} has been unloaded')

	@app_commands.autocomplete(cog_name=cog_name_autocomplete)
	@CogManager.command(name='reload', description='Reloads a cog by module name (Cogs.<Name>)')
	@owner_only()
	@is_channel(BOT_COMMANDS_ID)
	async def reload(self, interaction: discord.Interaction, cog_name: str):
		try:
			await self.bot.unload_extension(f'Cogs.{cog_name}')
		except commands.ExtensionNotLoaded:
			pass
		except commands.ExtensionNotFound:
			await interaction.response.send_message('Cog not found')
			return
		try:
			await self.bot.load_extension(f'Cogs.{cog_name}')
		except commands.ExtensionAlreadyLoaded:
			await interaction.response.send_message(f'{cog_name} is already loaded')
		except commands.ExtensionNotFound:
			await interaction.response.send_message('Cog not found')
		else:
			await interaction.response.send_message(f'{cog_name} has been reloaded')


	@app_commands.command(name="sync", description="Globally sync slash commands.")
	@owner_only()
	@is_channel(BOT_COMMANDS_ID)
	async def sync(self, interaction: discord.Interaction):
     
		await interaction.response.defer(thinking=True)

		synced = await self.bot.tree.sync()

		await interaction.followup.send(
			f"Synced **{len(synced)}** global slash commands."
		)


async def setup(bot):
	await bot.add_cog(UnloadCog(bot))