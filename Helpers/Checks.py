from discord import app_commands
import discord

# Replace with your Discord ID
OWNER_ID = 316384336859627530

def owner_only():
    """Custom owner-only check for slash commands."""
    async def predicate(interaction: discord.Interaction) -> bool:
        return interaction.user.id == OWNER_ID
    return app_commands.check(predicate)


def is_channel(channel_id: int):
    """Custom channel-only check for slash commands."""
    async def predicate(interaction: discord.Interaction) -> bool:
        return interaction.channel.id == channel_id
    return app_commands.check(predicate)