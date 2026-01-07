from telethon import TelegramClient, events
from telethon.tl.functions.account import UpdateProfileRequest
from datetime import datetime, time
import asyncio
import json
import os

api_id = 33920705
api_hash = "558827a900cbb7b3af4a8df43c401461"

CONFIG_FILE = "config.json"

default_config = {
    "time_enabled": True,
    "reply_enabled": True,
    "base_name": "Shoxro'z",
    "day_text": "Salom",
    "night_text": "Bandman",
    "ignored_users": []
}

if not os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "w") as f:
        json.dump(default_config, f, indent=4)

def load_config():
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_config(cfg):
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=4)

client = TelegramClient("userbot", api_id, api_hash)
OWNER_ID = 8197169253

# ====== SOATLI ISM ======
async def name_time_loop():
    while True:
        cfg = load_config()
        if cfg["time_enabled"]:
            now = datetime.now().strftime("%H:%M")
            name = f"{cfg['base_name']} {now}"
            try:
                await client(UpdateProfileRequest(first_name=name))
            except:
                pass
        await asyncio.sleep(60)

# ====== BUYRUQLAR ======
@client.on(events.NewMessage(outgoing=True, pattern=r"\.(\w+)(.*)"))
async def commands(event):
    global OWNER_ID
    if OWNER_ID is None:
        OWNER_ID = event.sender_id

    if event.sender_id != OWNER_ID:
        return

    cmd = event.pattern_match.group(1)
    arg = event.pattern_match.group(2).strip()
    cfg = load_config()

    if cmd == "time":
        cfg["time_enabled"] = (arg == "on")
        save_config(cfg)
        await event.reply(f"⏰ Soat: {arg.upper()}")

    elif cmd == "reply":
        cfg["reply_enabled"] = (arg == "on")
        save_config(cfg)
        await event.reply(f"💬 Avto-javob: {arg.upper()}")

    elif cmd == "day":
        cfg["day_text"] = arg
        save_config(cfg)
        await event.reply("🌞 Kunduzgi matn o‘zgardi")

    elif cmd == "night":
        cfg["night_text"] = arg
        save_config(cfg)
        await event.reply("🌙 Tungi matn o‘zgardi")

    elif cmd == "name":
        cfg["base_name"] = arg
        save_config(cfg)
        await event.reply(f"👤 Ism: {arg}")

    elif cmd == "ignore":
        uid = event.chat_id
        if uid not in cfg["ignored_users"]:
            cfg["ignored_users"].append(uid)
            save_config(cfg)
            await event.reply("🚫 Bu odam avto-javobdan chiqarildi")

    elif cmd == "unignore":
        uid = event.chat_id
        if uid in cfg["ignored_users"]:
            cfg["ignored_users"].remove(uid)
            save_config(cfg)
            await event.reply("✅ Avto-javob qayta yoqildi")

    elif cmd == "ignorelist":
        if not cfg["ignored_users"]:
            await event.reply("📭 Ro‘yxat bo‘sh")
        else:
            await event.reply(
                "🚫 Avto-javobsiz odamlar soni: "
                + str(len(cfg["ignored_users"]))
            )

    elif cmd == "status":
        await event.reply(
            f"⏰ Soat: {'ON' if cfg['time_enabled'] else 'OFF'}\n"
            f"💬 Avto-javob: {'ON' if cfg['reply_enabled'] else 'OFF'}\n"
            f"🚫 Ignore: {len(cfg['ignored_users'])} ta\n"
            f"👤 Ism: {cfg['base_name']}"
        )

# ====== AVTO JAVOB ======
@client.on(events.NewMessage(incoming=True))
async def auto_reply(event):
    if not event.is_private:
        return

    cfg = load_config()

    if not cfg["reply_enabled"]:
        return

    if event.sender_id in cfg["ignored_users"]:
        return

    now = datetime.now().time()
    if time(7, 0) <= now < time(22, 0):
        await event.reply(cfg["day_text"])
    else:
        await event.reply(cfg["night_text"])

# ====== START ======
async def main():
    await client.start()
    client.loop.create_task(name_time_loop())
    print("✅ Userbot ishga tushdi")
    await client.run_until_disconnected()

client.loop.run_until_complete(main())
