import discord
from discord.ext import commands
import aiohttp
import requests

API_KEY = "xQ2mqyCTouHeGI57"

class ElimMemberList(commands.Cog, name = "ElimMemberList" ):
	def __init__(self, bot):
		self.bot = bot
		
	@commands.command(name = 'list' )
	async def example(self, ctx):


		response = requests.get(f"https://api.torn.com/torn/score?key={API_KEY}&comment=TornAPI&selections=competition").json()
		
		competition = response["competition"]

		teams = competition["teams"]




		# Dictionary to hold all team variables if you want to inspect later
		team_vars = {}

		for t in teams:
			team_name = t["name"]

			# Convert team name → valid Python variable name
			var_name = team_name.replace(" ", "_")

			# The team JSON object
			team_obj = {
				"position": t["position"],
				"teamID": t["teamID"],
				"name": t["name"],
				"score": t["score"],
				"lives": t["lives"],
				"participants": t["participants"],
				"wins": t["wins"],
				"losses": t["losses"],
			}

			# Create the variable dynamically
			globals()[var_name] = team_obj

			# Also store in a dict if you'd like clean access
			team_vars[var_name] = team_obj

			print(f"Team: {team_name}, Participants: {team_obj['participants']}")
			await ctx.send(f"Team: {team_name}, Participants: {team_obj['participants']}")
			















		return
      
        

async def setup(bot):
	await bot.add_cog(ElimMemberList(bot))