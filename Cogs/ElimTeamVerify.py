import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import aiohttp
import asyncio

from Helpers.Checks import is_channel
from Helpers.Exceptions import TornAPIError
from bot import BOT_COMMANDS_ID, api_key_cycle

ROLE_ID = 1446516304420012084



class ElimTeamVerify(commands.Cog, name="ElimTeamVerify"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.session = bot.session

    
    
    #API FETCHING
    async def fetch_torn_api(self, type: str, category: str, selections: Optional[str] = None, user_id: Optional[int] = None):

        API_KEY = next(api_key_cycle)
        if user_id is None:
            url = f"https://api.torn.com/v2/{type}/{category}?{selections}key={API_KEY}"
        elif selections is None:
            url = f"https://api.torn.com/v2/{type}/{user_id}/{category}?key={API_KEY}"
        elif selections is None and user_id is None:
            url = f"https://api.torn.com/v2/{type}/{category}?key={API_KEY}"
        else:
            url = f"https://api.torn.com/v2/{type}/{user_id}/{category}?{selections}key={API_KEY}"
        try:
            async with self.session.get(url, timeout=10) as resp:
                if resp.status != 200:
                    raise TornAPIError(f"API request failed with status {resp.status}")
                return await resp.json()

        except asyncio.TimeoutError:
            raise TornAPIError("Torn API request timed out.")
        except Exception as e:
            raise TornAPIError(f"API request failed for unknown reasons: {e}")
        
        
        
        

    @app_commands.command(name="velim", description="verifies elimination team")
    @is_channel(BOT_COMMANDS_ID)
    async def velim(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=False)
        guild = interaction.guild
        if guild is None:
            await interaction.followup.send("This command can only be used in a server.", ephemeral=True)
            return

        role = guild.get_role(ROLE_ID)
        if role is None:
            await interaction.followup.send("Role not found in this server.", ephemeral=True)
            return

        missing_members = [m for m in guild.members if role not in m.roles]

        if not missing_members:
            await interaction.followup.send(f"Everyone has the {role.name} role!", ephemeral=True)
            return

        
        
        
        
        
        
        
        
        
        
        
        
    
        results = []
        channel = self.bot.get_channel(BOT_COMMANDS_ID)
        for member in missing_members:
            if member.bot:
                continue
            print (f"Verifying {member.display_name}")
            try:
                api_call = await self.fetch_torn_api("user", "competition", user_id=member.id)
                if "error" in api_call:
                    code = api_call["error"].get("code", "Unknown")
                    msg = api_call["error"].get("error", "Unknown error")
                    results.append(f"🟡 {member.mention} - API error: code {code} - {msg}")
                    continue
                team = api_call["competition"]["team"]
                if team.lower() == "pink power":
                    await member.add_roles(role, reason="Verified elimination team member")
                    results.append(f"✅ {member.mention} verified and role assigned")
                else:
                    results.append(f"❌ {member.mention} is not on the Pink Power team")
            except TornAPIError as e:
                results.append(f"🟡 Failed to verify {member.mention}: {e}")
                continue
        await interaction.followup.send("Verification results:\n" + "\n".join(results),ephemeral=False)
            
async def setup(bot: commands.Bot):
    await bot.add_cog(ElimTeamVerify(bot))