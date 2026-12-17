
import discord
from discord.ext import commands, tasks
import os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"WD40 Tournament Bot działa: {bot.user}")
    daily_schedule.start()

@tasks.loop(hours=24)
async def daily_schedule():
    channel_id = int(os.getenv("CHANNEL_ID", "0"))
    channel = bot.get_channel(channel_id)

    if channel:
        await channel.send(
            "🏆 **WD40 – TURNIEJE ROCKET LEAGUE**\n"
            "Dzisiejsza rozpiska turniejów pojawi się tutaj!"
        )

@bot.command()
async def test(ctx):
    await ctx.send("🏆 WD40 Tournament Bot działa!")

bot.run(TOKEN)
