import discord
from discord.ext import commands
import time

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

CONFIG = {
    "role_name": "Member"
}

last_msg = {}
COOLDOWN = 3

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    now = time.time()
    uid = message.author.id

    if uid in last_msg and now - last_msg[uid] < COOLDOWN:
        return

    last_msg[uid] = now
    await bot.process_commands(message)

@bot.event
async def on_member_join(member):
    role = discord.utils.get(member.guild.roles, name=CONFIG["role_name"])
    if role:
        await member.add_roles(role)

async def send_message(channel_id, msg):
    await bot.wait_until_ready()
    channel = bot.get_channel(int(channel_id))
    if channel:
        await channel.send(msg)

def run_bot(token):
    bot.run(token)
