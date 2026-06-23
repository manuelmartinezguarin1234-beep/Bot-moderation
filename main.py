import discord
from discord.ext import commands
import json
import os
from datetime import timedelta

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

DB_FILE = "warns.json"

def cargar_warns():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def guardar_warns(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=4)

warns_data = cargar_warns()

@bot.event
async def on_ready():
    print(f"Bot encendido: {bot.user}")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, razon="Sin razón"):
    await member.ban(reason=razon)
    await ctx.send(f"🔨 {member} baneado. Razón: {razon}")

@bot.command()
@commands.has_permissions(moderate_members=True)
async def mute(ctx, member: discord.Member, minutos: int, *, razon="Sin razón"):
    await member.timeout(timedelta(minutes=minutos), reason=razon)
    await ctx.send(f"🔇 {member} muteado {minutos} min. Razón: {razon}")

@bot.command()
@commands.has_permissions(moderate_members=True)
async def unmute(ctx, member: discord.Member):
    await member.timeout(None)
    await ctx.send(f"🔊 {member} desmuteado")

@bot.command()
@commands.has_permissions(kick_members=True)
async def warn(ctx, member: discord.Member, *, razon="Sin razón"):
    user_id = str(member.id)

    if user_id not in warns_data:
        warns_data[user_id] = []

    warns_data[user_id].append({
        "razon": razon,
        "mod": str(ctx.author)
    })

    total = len(warns_data[user_id])
    guardar_warns(warns_data)

    await ctx.send(f"⚠️ {member} warn {total}/3. Razón: {razon}")

    if total >= 3:
        await member.ban(reason="3 warns")
        await ctx.send(f"🔨 {member} baneado por 3 warns")
        warns_data[user_id] = []
        guardar_warns(warns_data)

@bot.command()
async def warns(ctx, member: discord.Member):
    user_id = str(member.id)
    lista = warns_data.get(user_id, [])

    if not lista:
        await ctx.send(f"{member} sin warns")
        return

    texto = "\n".join(
        [f"{i+1}. {w['razon']} - {w['mod']}" for i, w in enumerate(lista)]
    )

    await ctx.send(
        f"{member} tiene {len(lista)} warns:\n{texto}"
    )

bot.run(os.getenv("MTUxOTA2NTMwNTQ1ODkzNzk4Nw.GOxtzs.FC9oD2Jy68RKZdG60STD9YIsI6SsDVy11sOBwI"))
