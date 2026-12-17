
import discord
from discord.ext import commands, tasks
import os
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
TZ = ZoneInfo("Europe/Warsaw")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

last_schedule_date = None

def create_schedule():
    now = datetime.now(TZ)

    events = [
        ("Extra Modes", "14:00"),
        ("2v2", "16:00"),
        ("3v3", "18:00"),
        ("2v2", "20:00"),
        ("3v3", "22:00"),
    ]

    if now.weekday() < 5:
        events.append(("Soccar / Heatseeker", "19:00"))
    else:
        events.append(("Soccar / Heatseeker", "15:00"))

    events.sort(key=lambda event: event[1])

    lines = [
        "🏆 **WD40 – TURNIEJE ROCKET LEAGUE EU**",
        "📅 Dzisiejsza rozpiska:",
        ""
    ]

    for name, hour in events:
        lines.append(f"🕒 **{hour}** – {name}")

    lines.extend([
        "",
        "⚠️ Godziny orientacyjne. Sprawdź aktualny harmonogram w grze."
    ])

    return "\n".join(lines)

async def get_tournament_channel():
    if CHANNEL_ID == 0:
        return None

    channel = bot.get_channel(CHANNEL_ID)

    if channel is None:
        try:
            channel = await bot.fetch_channel(CHANNEL_ID)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return None

    return channel

@bot.event
async def on_ready():
    print(f"WD40 Tournament Bot działa: {bot.user}")

    if not daily_schedule.is_running():
        daily_schedule.start()

@tasks.loop(seconds=30)
async def daily_schedule():
    global last_schedule_date

    now = datetime.now(TZ)

    if now.hour == 8 and now.minute == 0:
        if last_schedule_date != now.date():
            channel = await get_tournament_channel()

            if channel:
                await channel.send(create_schedule())
                last_schedule_date = now.date()

@bot.command()
async def turniej(ctx):
    if ctx.channel.id != CHANNEL_ID:
        await ctx.reply("❌ Tej komendy można używać tylko na kanale turniejowym.")
        return

    channel = await get_tournament_channel()

    if channel is None:
        await ctx.reply("❌ Nie mogę znaleźć kanału turniejowego. Sprawdź CHANNEL_ID.")
        return

    await channel.send(create_schedule())

@bot.command()
async def test(ctx):
    await ctx.send("🏆 WD40 Tournament Bot działa!")

bot.run(TOKEN)
