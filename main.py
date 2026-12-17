
import discord
from discord.ext import commands, tasks
import os
from datetime import datetime, time
from zoneinfo import ZoneInfo

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
TZ = ZoneInfo("Europe/Warsaw")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

TOURNAMENTS = [
    ("Extra Modes", "14:00"),
    ("2v2", "16:00"),
    ("3v3", "18:00"),
    ("2v2", "20:00"),
    ("3v3", "22:00"),
]

def create_schedule():
    now = datetime.now(TZ)
    events = list(TOURNAMENTS)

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
        "⚠️ Godziny są orientacyjne. Sprawdź aktualny harmonogram w grze."
    ])

    return "\n".join(lines)

async def send_schedule():
    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        await channel.send(create_schedule())
        return True
    return False

@bot.event
async def on_ready():
    print(f"WD40 Tournament Bot działa: {bot.user}")
    if not daily_schedule.is_running():
        daily_schedule.start()

@tasks.loop(seconds=30)
async def daily_schedule():
    now = datetime.now(TZ)

    if now.hour == 8 and now.minute == 0:
        today = now.date()
        if daily_schedule.last_date != today:
            if await send_schedule():
                daily_schedule.last_date = today

daily_schedule.last_date = None

@bot.command()
async def turniej(ctx):
    if await send_schedule():
        await ctx.send("✅ Rozpiska została wysłana na kanał ogłoszeń!")
    else:
        await ctx.send("❌ Nie mogę znaleźć kanału. Sprawdź CHANNEL_ID.")

@bot.command()
async def test(ctx):
    await ctx.send("🏆 WD40 Tournament Bot działa!")

bot.run(TOKEN)
