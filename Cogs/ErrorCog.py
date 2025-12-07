import discord
from discord.ext import commands
from discord import app_commands

from bot import API_KEY, LOG_CHANNEL_ID, SUPPLIER_CHANNEL_ID, SUPPLY_REQUEST_CHANNEL_ID, BOT_COMMANDS_ID

class ErrorCog(commands.Cog, name="ErrorCog"):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

        # Register the global slash command error handler
        self.bot.tree.error(self.on_app_command_error_global)

    async def on_app_command_error_global(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ):
        # Unwrap original error if it's a CommandInvokeError
        error = getattr(error, "original", error)

        # Handle check failures (e.g., channel restrictions, permissions)
        if isinstance(error, app_commands.CheckFailure):
            try:
                await interaction.response.send_message(
                    f"This command may not be used in this channel.", ephemeral=True
                )
            except Exception:
                try:
                    await interaction.followup.send(
                        f"This command may not be used in this channel.", ephemeral=True
                    )
                except Exception:
                    pass
            return

        # Ignore not found-like errors
        if isinstance(error, app_commands.CommandNotFound):
            return

        # Log unexpected errors
        print(f"Unhandled command error: {error}")

        # Notify bot owner
        try:
            owner = await self.bot.fetch_user(316384336859627530)
            await owner.send(
                f"Error occurred. Interaction command: {interaction.command}; "
                f"Server: {interaction.guild}; User: {interaction.user}. Check logs."
            )
        except Exception:
            pass

        # Notify the user
        try:
            await interaction.response.send_message(
                "An unknown error occurred. The owner will be notified.", ephemeral=True
            )
        except Exception:
            # If response already sent or fails, try followup
            try:
                await interaction.followup.send(
                    "An unknown error occurred. The owner will be notified.", ephemeral=True
                )
            except Exception:
                pass


async def setup(bot: commands.Bot):
    await bot.add_cog(ErrorCog(bot))
