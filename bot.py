#!/usr/bin/env python3

import os
from dotenv import load_dotenv
import discord
from discord.ext import commands
import requests

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = commands.Bot(command_prefix="wb.", intents=intents, help_command=None)
load_dotenv()

useragent = os.getenv("useragent")
if not useragent:
    useragent = "Discord WikiBot (https://github.com/rock3tsprocket/wikipedia-bot-discord)"

@bot.hybrid_command(name="help", description="How to use the bot")
async def help(ctx):
    await ctx.send(f"`@{bot.user.display_name} what is [something]`: Searches for the specified Wikipedia page\n"
              "`/whatis [something]` (slash command): Same thing as above command")

def get_wikipedia_article(title):
    headers = { "User-Agent": useragent}
    params = { "q": title.replace(" ", "_"), "limit": "1" }

    r = requests.get("https://api.wikimedia.org/core/v1/wikipedia/en/search/title", headers=headers, params=params )
    try:
        title = r.json()["pages"][0]["key"]
    except IndexError:
        return "Page does not exist, perhaps you made a typo."
    return f"https://en.wikipedia.org/wiki/{title}"

@bot.hybrid_command(name="whatis", description="Search for an article")
async def whatis(interaction: discord.Interaction, article: str):
    await interaction.send(get_wikipedia_article(article))

@bot.event
async def on_message(message):
    if message.author.id == bot.user.id:
        return
    if message.content.lower().startswith(f"{bot.user.mention} what is"):
        requested_article = message.content.lower()[len(bot.user.mention + ' what is'):]
        requested_article = requested_article[0].upper()+requested_article[1:]
        await message.reply(get_wikipedia_article(requested_article))
        return
    await bot.process_commands(message)

@bot.hybrid_command(name="sync")
async def sync(ctx):
    print()
    if int(ctx.author.id) == int(os.getenv("ownerid")):
        synced = await bot.tree.sync(guild=None)
        await ctx.send(f"Synced {len(synced)} commands")
        print(f"Synced {len(synced)} commands")
    else:
        return

bot.run(os.getenv("token"))
