import asyncio
import aiohttp
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError
import json
import requests
import random

api_id = 'YOUR_API_ID'
api_hash = 'YOUR_API_HASH'
phone = 'YOUR_PHONE_NUMBER'

test_channels = [
    'tipkhimki',
    'chilldevops',
    'durov',
    'mash',
    'topor',
    'petrovtel',
    'SvetEKB',
    'milinfolive'
]

webhook_url = 'YOUR_N8N_INGEST_WEBHOOK_URL'

client = TelegramClient('tg_n8n_parser', api_id, api_hash)

@client.on(events.NewMessage(chats=test_channels))
async def new_message_handler(event):
    try:
        payload = {
            "event": "new_message",
            "source": "parc",
            "channel_username": event.chat.username or "unknow",
            "channel_title": getattr(event.chat, 'title', 'Личный чат'),
            "message_id": event.id,
            "date": event.date.isoformat(),
            "text": event.message.message or "[без текста]",
            "sender_id": event.sender.id,
            "sender_username": getattr(event.sender, 'username', None) if event.sender else None,
            "is_forwarded": bool(event.message.fwd_from),
            "has_media": bool(event.message.media),
        "full_raw": str(event.message)[:800]
    }

        print("/n" + "="*60)
        print(f"📨 НОВОЕ СООБЩЕНИЕ из @{payload['channel_username']}")
        print(f"ID: {payload['message_id']} | Дата: {payload['date']}")
        print(f"Текст: {payload['text'][:150]}{'...' if len(payload['text']) > 150 else ''}")
   
        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload, timeout=15) as response:
                if response.status in (200, 201):
                    print("✅ УСПЕШНО отправлено в n8n!")
                else:
                    error_text = await response.text()
                    print(f"❌ Ошибка webhook: {response.status} — {error_text[:300]}")
    
    except Exception as e:
        print(f"⚠️ Ошибка обработки: {e}")

async def main():
    print("🚀 ТЕСТОВЫЙ ПАРСЕР ЗАПУЩЕН")
    print(f"Слушаем каналы: {test_channels}")
    print(f"Webhook: {webhook_url}\n")

    await client.start(phone=phone)

    # Подключаемся к каналам
    for ch in test_channels:
        try:
            entity = await client.get_entity(ch)
            print(f"✅ Подключён к @{entity.username or ch}")
        except Exception as e:
            print(f"⚠️ Проблема с {ch}: {e}")
    
    print("\n👀 ЖДУ НОВЫЕ СООБЩЕНИЯ... (нажми Ctrl+C чтобы остановить)")
    await client.run_until_disconnected()

if __name__ == '__main__':
    asyncio.run(main())

