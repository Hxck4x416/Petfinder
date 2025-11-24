import discord
from discord.ext import commands
import asyncio
import websockets
import json

TOKEN = "MTQ0MTUyMTc5MjQ0NjM2NTcxOA.GMiNgW.QzS-lqlOp8fEtB_7D9Csloh5jNMCQITiXpc_Wo"
CHANNEL_ID = 1428831236117499914       # canal normal
CHANNEL_PREMIUM = 1428831331738976406  # <<--- PON AQUÍ EL CANAL DE LOS +100M/s

WS_URL = "ws://144.172.110.44:1488"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# ---------- FORMATEAR MENSAJE ----------
def format_message(data):
    name = data.get("name", "Unknown")
    money = data.get("money", "Unknown")
    jobid = data.get("jobid", "Unknown")

    formatted = (
        f"**Name:** {name}\n"
        f"**Money:** {money}\n"
        f"**JobID:** `{jobid}`"
    )

    return formatted


# ---------- EXTRAER NÚMERO DE MONEY ----------
def parse_money(money_str):
    """
    Convierte textos como:
    "$22.5M/s" → 22_500_000
    "$1.2B/s"  → 1_200_000_000
    "$950K/s"  → 950_000
    """
    try:
        money_str = money_str.replace("$", "").replace("/s", "").upper()

        if money_str.endswith("M"):
            return float(money_str[:-1]) * 1_000_000
        elif money_str.endswith("B"):
            return float(money_str[:-1]) * 1_000_000_000
        elif money_str.endswith("K"):
            return float(money_str[:-1]) * 1_000
        else:
            return float(money_str)
    except:
        return 0


# ---------- WEBSOCKET LISTENER ----------
async def listen_ws():
    await bot.wait_until_ready()
    channel_normal = bot.get_channel(CHANNEL_ID)
    channel_premium = bot.get_channel(CHANNEL_PREMIUM)

    if channel_normal is None:
        print("❌ Canal normal no encontrado, revisa el ID")
        return

    if channel_premium is None:
        print("❌ Canal premium no encontrado, revisa el ID")
        return

    while True:
        try:
            print("🔌 Conectando a WebSocket...")
            async with websockets.connect(WS_URL) as ws:
                print("✅ Conectado al WebSocket")

                async for message in ws:
                    try:
                        data = json.loads(message)
                        formatted = format_message(data)

                        money_value = parse_money(data.get("money", "0"))

                        # FILTRO: si es ≥100M/s va al otro canal
                        if money_value >= 100_000_000:
                            await channel_premium.send(formatted)
                        else:
                            await channel_normal.send(formatted)

                    except Exception as e:
                        print(f"Error al procesar mensaje: {e}")

        except Exception as e:
            print(f"WebSocket cerrado → Reintentando… ({e})")
            await asyncio.sleep(2)


# ---------- USAR setup_hook ----------
@bot.event
async def setup_hook():
    bot.loop.create_task(listen_ws())


# ---------- INICIAR BOT ----------
bot.run(TOKEN)
