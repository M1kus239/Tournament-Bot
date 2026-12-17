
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

    lines = [
        "🏆 **WD40 – TURNIEJE ROCKET LEAGUE EU**",
        f"📅 Rozpiska na {now.strftime('%d.%m.%Y')}",
        "",
    ]

    for hour in range(15, 23):
        lines.append(f"🕒 **{hour:02d}:00** – Turniej Rocket League")

    lines.append("")
    lines.append("Godziny podane w czasie polskim.")

    return "\n".join(lines)


async def get_tournament_channel():
    if CHANNEL_ID == 0:
        return None

    try:
        return await bot.fetch_channel(CHANNEL_ID)
    except (discord.NotFound, discord.Forbidden, discord.HTTPException):
        return None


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
        await ctx.reply("❌ Użyj tej komendy na kanale turniejowym.")
        return

    channel = await get_tournament_channel()

    if channel:
        await channel.send(create_schedule())
    else:
        await ctx.reply("❌ Nie mogę znaleźć kanału turniejowego.")


@bot.command()
async def test(ctx):
    await ctx.send("🏆 WD40 Tournament Bot działa!")


bot.run(TOKEN)
