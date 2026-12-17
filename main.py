
import discord
from discord.ext import commands, tasks
import os
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
TZ = ZoneInfo("Europe/Warsaw")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Harmonogram orientacyjny oficjalnych turniejów EU.
# Godziny zimowe w Polsce.
TOURNAMENTS = [
    ("Extra Modes", 14, 0),
    ("2v2", 16, 0),
    ("3v3", 18, 0),
    ("2v2", 20, 0),
    ("3v3", 22, 0),
]

sent_reminders = set()
last_schedule_date = None

def today_schedule():
    now = datetime.now(TZ)
    day = now.weekday()

    events = list(TOURNAMENTS)

    if day < 5:
        events.append(("Soccar / Heatseeker", 19, 0))
    else:
        events.append(("Soccar / Heatseeker", 15, 0))

    return sorted(events, key=lambda x: (x[1], x[2]))

@bot.event
async def on_ready():
    print(f"WD40 Tournament Bot działa: {bot.user}")
    if not tournament_checker.is_running():
        tournament_checker.start()

@tasks.loop(seconds=30)
async def tournament_checker():
    global last_schedule_date

    if CHANNEL_ID == 0:
        return

    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        return

    now = datetime.now(TZ)
    today = now.date()

    if now.hour == 8 and now.minute == 0 and last_schedule_date != today:
        lines = [
            "🏆 **WD40 – OFICJALNE TURNIEJE ROCKET LEAGUE EU**",
            "Godziny według orientacyjnego harmonogramu:",
            ""
        ]

        for name, hour, minute in today_schedule():
            lines.append(f"🕒 **{hour:02d}:{minute:02d}** – {name}")

        lines.append("")
        lines.append("⚠️ Sprawdź aktualny harmonogram w grze.")
        await channel.send("\n".join(lines))
        last_schedule_date = today

    for name, hour, minute in today_schedule():
        event_time = datetime.combine(
            today, time(hour, minute), tzinfo=TZ
        )
        reminder_time = event_time - timedelta(minutes=15)
        key = f"{today}-{name}-{hour}-{minute}"

        if reminder_time <= now < event_time and key not in sent_reminders:
            await channel.send(
                f"🔔 **Za 15 minut: {name}!** "
                f"Turniej Rocket League EU rozpoczyna się o {hour:02d}:{minute:02d}."
            )
            sent_reminders.add(key)

@bot.command()
async def test(ctx):
    await ctx.send("🏆 WD40 Tournament Bot działa!")

bot.run(TOKEN)
