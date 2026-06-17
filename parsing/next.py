import requests
import os
from telethon.sync import TelegramClient

api_id = 'YOUR_API_ID'
api_hash = 'YOUR_API_HASH'
target_channel = 'YOUR_TARGET_CHANNEL'
webhook_url = 'YOUR_N8N_SUMMARY_WEBHOOK_URL'

base_path = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(base_path, 'tg_n8n_parser')

def get_summary_and_post():
    print(f"--- Запуск задачи: {os.path.basename(__file__)} ---")
    
    response = requests.get(webhook_url)
    summary_text = response.text

    if not summary_text:
        print("Ошибка: Вебхук вернул пустой текст")
        return

    with TelegramClient(session_path, api_id, api_hash) as client:
        max_len = 4000
        
        if len(summary_text) <= max_len:

            client.send_message(target_channel, summary_text)
        else:
            print(f"Текст слишком большой, разбиваю ({len(summary_text)})")
            paragraphs = summary_text.split('\n')
            current_chunk = ""

            for p in paragraphs:
                  if len(current_chunk) + len(p) + 1 <= max_len:
                      current_chunk += p + '\n'
                  else:
                      if current_chunk:
                          client.send_message(target_channel, current_chunk.strip())
                      if len(p) > max_len:
                          for i in range(0, len(p), max_len):
                              client.send_message(target_channel, p[i:i+max_len])
                          current_chunk = ""
                      else:
                          current_chunk = p + '\n'
            if current_chunk:
                client.send_message(target_channel, current_chunk.strip())
            

if __name__ == '__main__':
    get_summary_and_post()
