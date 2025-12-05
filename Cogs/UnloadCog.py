import discord
from discord.ext import commands


class UnloadCog(commands.Cog, name = "Cog Manager" ):
	def __init__(self, bot):
		self.bot = bot
	
	@commands.group(name = 'cog', description = 'Cog manager')
	@commands.is_owner()
	async def errors(self, ctx):
		if ctx.invoked_subcommand is None:
			await ctx.send('The available options are: "list", "enable", and "disable"')
			return
			
			
	@errors.command(name = 'list', description = 'Lists Cogs' )
	async def list(self, ctx):
		ListOfCogs = self.bot.Cogs
		cog_list = []
		for NameOfCog,ClassOfCog in ListOfCogs.items():
			cog_list.append(NameOfCog)
		await ctx.send(str(cog_list).strip('][').replace("'", ''))

	@errors.command(name = 'enable', description = 'Enables Cogs' )
	async def enable(self, ctx, cog_name):
		try:
			self.bot.load_extension(f'Cogs.{cog_name}')
		except commands.ExtensionAlreadyLoaded:
			await ctx.send(f'{cog_name} is already loaded')
		except commands.ExtensionNotFound:
			await ctx.send('Cog not found')
		else:
			await ctx.send(f'{cog_name} has been loaded')


	@errors.command(name = 'disable', description = 'Disables Cogs' )
	async def disable(self, ctx, cog_name):
		try:
			self.bot.unload_extension(f'Cogs.{cog_name}')
		except commands.ExtensionNotLoaded:
			await ctx.send(f'{cog_name} is already unloaded')
		except commands.ExtensionNotFound:
			await ctx.send('Cog not found')
		else:
			await ctx.send(f'{cog_name} has been unloaded')

	@errors.command(name = 'reload', description = 'Reloads Cogs' )
	async def reload(self, ctx, cog_name):
		try:
			self.bot.unload_extension(f'Cogs.{cog_name}')
		except commands.ExtensionNotLoaded:
			return
		except commands.ExtensionNotFound:
			await ctx.send('Cog not found')
		else:
			await ctx.send(f'{cog_name} has been unloaded')
		try:
			self.bot.load_extension(f'Cogs.{cog_name}')
		except commands.ExtensionAlreadyLoaded:
			return
		except commands.ExtensionNotFound:
			await ctx.send('Cog not found')
		else:
			await ctx.send(f'{cog_name} has been loaded')
		
		
async def setup(bot):
	await bot.add_cog(UnloadCog(bot))