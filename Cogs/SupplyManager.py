import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional
import itertools
import asyncio


from Helpers.Checks import is_channel
from Helpers.Exceptions import TornAPIError
from bot import LOG_CHANNEL_ID, SUPPLIER_CHANNEL_ID, SUPPLY_REQUEST_CHANNEL_ID, api_key_cycle

ITEMS = {
    "MED": ["Morphine", "FAK", "SFAK"],
    "MED-BB": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
    "TEMP": ["HEG", "Smoke", "Tear Gas", "Pepper Spray", "Flash", "Grenade"],
    "ENERGY": ["Xanax", "FHC", "Goose Juice", "Damp Valley", "Crocozade", "20e Can", "25e Can", "30e Can"]
}


class SupplyButtons(discord.ui.View):
    def __init__(self, bot: commands.Bot, category: str, item: str, quantity: int, user: discord.User):
        super().__init__(timeout=None)
        self.bot = bot
        self.category = category
        self.item = item
        self.quantity = quantity
        self.user = user

    async def log_action(self, interaction: discord.Interaction, approved: bool):
        log_channel = self.bot.get_channel(LOG_CHANNEL_ID)
        if log_channel:
            emoji = "✅" if approved else "❌"
            action = "accepted" if approved else "denied"
            qty_text = f"(x{self.quantity}) " if self.quantity else "(x1) "
            await log_channel.send(
                f"{emoji} {self.user.display_name} requested **{qty_text}{self.item} ({self.category})** {action} by {interaction.user.display_name}"
            )
            try:
                await self.user.send(
                    f"Your request for **{qty_text}{self.item} ({self.category})** has been {action}."
                )
            except discord.Forbidden:
                pass
        await interaction.message.delete()

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.green)
    async def accept_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.log_action(interaction, approved=True)

    @discord.ui.button(label="Deny", style=discord.ButtonStyle.red)
    async def deny_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.log_action(interaction, approved=False)






class SupplyManager(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.session = bot.session



    #API FETCHING
    async def fetch_torn_api(self, type: str, category: str, selections: str, user_id: Optional[int] = None):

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



    # --- Command Group ---
    supply_group = app_commands.Group(name="supply", description="Check supply status")


    #EMBED GENERATION
    async def send_to_supply_channel(self, user: discord.User, category: str, item: str, quantity: int):

        api_call = await self.fetch_torn_api("user", "personalstats", "stat=networth&", user.id)
        user_nw = api_call["personalstats"][0]["value"]


        """Send an embed to the supply channel with all relevant info."""
        channel = self.bot.get_channel(SUPPLIER_CHANNEL_ID)
        if not channel:
            print("Supply channel not found")
            return

        embed = discord.Embed(
            title=f"Supply Request: {category} - {item}",
            color=discord.Color.green()
        )

        embed.add_field(name="Submitted by", value=user.display_name, inline=False)
        embed.add_field(name="Net Worth", value=f'${user_nw:,}', inline=False)
        embed.add_field(name="Category", value=category, inline=True)
        embed.add_field(name="Item", value=item, inline=True)
        embed.add_field(name="Quantity", value=quantity, inline=True)

        view = SupplyButtons(self.bot, category, item, quantity, user)
        await channel.send("<@&1446503984922755192>", embed=embed, view=view)










    











    # --- MED Subcommand ---
    @supply_group.command(name="med", description="MED items")
    @is_channel(SUPPLY_REQUEST_CHANNEL_ID)
    @app_commands.choices(item=[app_commands.Choice(name=i, value=i) for i in ITEMS["MED"]])
    @app_commands.describe(quantity="Quantity for the item")
    async def med(self, interaction: discord.Interaction, item: str, quantity: int):
        qty_text = f" (x{quantity})"
        # Validate quantity
        if quantity <= 0:
            await interaction.response.send_message('`quantity` must be a positive integer.', ephemeral=True)
            return
        await interaction.response.send_message(f"Requested: **MED - {item}**{qty_text}", ephemeral=True)
        await self.send_to_supply_channel(interaction.user, "MED", item, quantity)






    # --- MED-BB Subcommand ---
    @supply_group.command(name="med_bb", description="MED Blood Bag items")
    @is_channel(SUPPLY_REQUEST_CHANNEL_ID)
    @app_commands.choices(item=[app_commands.Choice(name=i, value=i) for i in ITEMS["MED-BB"]])
    @app_commands.describe(quantity="Quantity for the item")
    async def med_bb(self, interaction: discord.Interaction, item: str, quantity: int):
        qty_text = f" (x{quantity})"
        # Validate quantity
        if quantity <= 0:
            await interaction.response.send_message('`quantity` must be a positive integer.', ephemeral=True)
            return
        await interaction.response.send_message(f"Requested: **MED-BB - {item}**{qty_text}", ephemeral=True)
        await self.send_to_supply_channel(interaction.user, "MED-BB", item, quantity)





    # --- TEMP Subcommand ---
    @supply_group.command(name="temp", description="TEMP items")
    @is_channel(SUPPLY_REQUEST_CHANNEL_ID)
    @app_commands.choices(item=[app_commands.Choice(name=i, value=i) for i in ITEMS["TEMP"]])
    @app_commands.describe(quantity="Quantity for the item")
    async def temp(self, interaction: discord.Interaction, item: str, quantity: int):
        qty_text = f" (x{quantity})"
        # Validate quantity
        if quantity <= 0:
            await interaction.response.send_message('`quantity` must be a positive integer.', ephemeral=True)
            return
        await interaction.response.send_message(f"Requested: **TEMP - {item}**{qty_text}", ephemeral=True)
        await self.send_to_supply_channel(interaction.user, "TEMP", item, quantity)





    # --- ENERGY Subcommand ---
    @supply_group.command(name="energy", description="ENERGY items")
    @is_channel(SUPPLY_REQUEST_CHANNEL_ID)
    @app_commands.choices(item=[app_commands.Choice(name=i, value=i) for i in ITEMS["ENERGY"]])
    @app_commands.describe(quantity="Quantity for the item")
    async def energy(self, interaction: discord.Interaction, item: str, quantity: int):
        qty_text = f" (x{quantity})"
        # Validate quantity
        if quantity <= 0:
            await interaction.response.send_message('`quantity` must be a positive integer.', ephemeral=True)
            return
        await interaction.response.send_message(f"Requested: **ENERGY - {item}**{qty_text}", ephemeral=True)
        await self.send_to_supply_channel(interaction.user, "ENERGY", item, quantity)






async def setup(bot: commands.Bot):
    await bot.add_cog(SupplyManager(bot))
