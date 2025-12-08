import discord
from discord.ext import commands
from discord import app_commands
import aiohttp
import asyncio
import itertools





from Helpers.Checks import is_channel
from bot import BOT_COMMANDS_ID, api_key_cycle


class ElimMemberList(commands.Cog, name="ElimMemberList"):
	def __init__(self, bot):
		self.bot = bot
		self.session = bot.session

	@app_commands.command(name='list', description='List elimination teams and participants')
	@is_channel(BOT_COMMANDS_ID)
	async def list(self, interaction: discord.Interaction):
		"""Fetch the Torn competition teams and list participants.

		This uses aiohttp with a timeout and sends the results in chunks if the
		formatted output would exceed Discord's message limits.
		"""
		await interaction.response.defer(thinking=True)
		API_KEY = next(api_key_cycle)
		url = f"https://api.torn.com/torn/score?key={API_KEY}&comment=TornAPI&selections=competition"

		try:
			async with self.session.get(url, timeout=10) as resp:
				if resp.status != 200:
					await interaction.followup.send(f"API request failed with status {resp.status}", ephemeral=True)
					return
				response = await resp.json()
		except asyncio.TimeoutError:
			await interaction.followup.send("Torn API request timed out.", ephemeral=True)
			return
		except Exception as e:
			await interaction.followup.send(f"Request failed: {e}", ephemeral=True)
			return

		competition = response.get("competition", {})
		teams = competition.get("teams", [])

		if not teams:
			await interaction.followup.send("No teams found or API returned no data.")
			return

		lines = [f"Team: {t.get('name','<unknown>')}, Participants: {t.get('participants',0)}" for t in teams]

		# Chunk output to stay under Discord message length limits (~2000 chars)
		chunks = []
		current = ""
		for line in lines:
			if len(current) + len(line) + 1 > 1900:
				chunks.append(current)
				current = line + "\n"
			else:
				current += line + "\n"
		if current:
			chunks.append(current)

		for chunk in chunks:
			await interaction.followup.send(chunk)


async def setup(bot):
	await bot.add_cog(ElimMemberList(bot))