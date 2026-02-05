import os
import requests
from . import logger

import html


def send_to_telegram(message_text, keyword_name=""):
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.error("❌ Missing Telegram bot token or chat ID.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    if keyword_name:
        title = f"📚 {html.escape(keyword_name)} Summary"
        formatted_message = f"<b>{title}</b>\n\n{message_text}"
    else:
        formatted_message = message_text

    payload = {
        'chat_id': TELEGRAM_CHAT_ID.strip(),
        'text': formatted_message,
        'parse_mode': 'HTML'
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            logger.info(f"✅ Successfully sent to Telegram ({keyword_name})")
            return True
        else:
            logger.error(
                f"❌ Telegram API Error: {response.status_code}, Cause: {response.text}"
            )
            return False
    except Exception as e:
        logger.error(f"❌ Failed to send message to Telegram: {e}")
        return False
