import asyncio
from telethon import TelegramClient, events
from datetime import datetime
from config import api_id, api_hash, bot_token, target_group_name

forwarding_active = True
forwarding_task = None

bot = TelegramClient('bot_session', api_id, api_hash).start(bot_token=bot_token)

async def forward_messages():
    client = TelegramClient('user_session', api_id, api_hash)
    await client.start()

    target_entity = None
    dialogs = await client.get_dialogs()
    for d in dialogs:
        if target_group_name.lower() in d.name.lower():
            target_entity = d.entity
            print(f"[DEBUG] Found target group: {d.name} ({d.id})")
            break

    if not target_entity:
        print(f"[ERROR] Не знайдено групу з назвою '{target_group_name}'. Перевірте акаунт user-клієнта!")
        global forwarding_active
        forwarding_active = False
        return

    try:
        await client.send_message(target_entity, "✅ Пересилка запущена")
    except Exception as e:
        print(f"[ERROR] Cannot send start notification: {e}")

    @client.on(events.NewMessage)
    async def handler(event):
        try:
            if not forwarding_active:
                return
            if event.out:
                return  

            sender = await event.get_sender()
            text_preview = (event.message.text or '')[:50]

            print(f"[DEBUG] New message from sender '{getattr(sender, 'username', sender.id)}': {text_preview}")

            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            sender_name = getattr(sender, 'username', str(sender.id))
            forwarded_text = f"🕒 {timestamp}\n👤 {sender_name}\n\n{event.message.text or ''}"

            if event.message.media:
                await client.send_file(target_entity, event.message.media, caption=forwarded_text)
            else:
                await client.send_message(target_entity, forwarded_text)

        except Exception as e:
            print(f"[ERROR] Exception in handler: {e}")

    print("[DEBUG] Forwarding started")
    await client.run_until_disconnected()
    print("[DEBUG] Forwarding stopped")

forwarding_task = asyncio.get_event_loop().create_task(forward_messages())

@bot.on(events.NewMessage(pattern='/start'))
async def start_forward(event):
    global forwarding_task, forwarding_active
    if forwarding_active:
        await event.reply("🚀 Пересилка вже запущена")
        return

    forwarding_active = True
    forwarding_task = asyncio.create_task(forward_messages())
    await event.reply("✅ Пересилка запущена")

@bot.on(events.NewMessage(pattern='/stop'))
async def stop_forward(event):
    global forwarding_active
    forwarding_active = False
    await event.reply("🛑 Пересилка зупинена")

@bot.on(events.NewMessage(pattern='/status'))
async def status_forward(event):
    status = "активна" if forwarding_active else "неактивна"
    await event.reply(f"📡 Статус пересилки: {status}")

print("Bot is running...")
bot.run_until_disconnected()
