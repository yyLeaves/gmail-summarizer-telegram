import os
import requests
from . import logger
from .logging_utils import get_summary_logger
from config import TARGET_LANGUAGE


def summarize_with_deepseek(email_content, keyword_name="默认"):
    if not email_content:
        return None

    prompt = f"""Summarize the key points of emails related to '{keyword_name}':

Subject: {email_content['subject']}
Sender: {email_content['sender']}
Date: {email_content['date']}

Email Body:
{email_content['body'][:5000]}...

Provide a concise summary in **{TARGET_LANGUAGE}**, including:
1. Main topics covered
2. Summary of each topic [with necessary links as superlink formats in telegram]

Notes:

1. Avoid using Chinese punctuation marks.
2. Use markdown [text](URL) or HTML <a href="URL">text</a> in bot messages
3. <b>bold</b> for important points, <i>italic</i> for emphasis.
4. For lists, use standard numbers (1., 2.) or bullets (•).
5. Format the summary in readable bullet points in HTML that is suitable for telegram chat."""

    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }

    payload = {
        "model": "deepseek-chat",
        "messages": [{
            "role": "user",
            "content": prompt
        }],
        "temperature": 0.7,
        "max_tokens": 1024
    }

    try:
        summary_logger = get_summary_logger(keyword_name)
        response = requests.post("https://api.deepseek.com/chat/completions",
                                 headers=headers,
                                 json=payload,
                                 timeout=30)

        if response.status_code == 200:
            result = response.json()
            summary = result['choices'][0]['message']['content']
            logger.info(f"✅ Deepseek summary generated ({keyword_name})")
            summary_logger.info(summary, extra={"keyword": keyword_name})
            return summary
        else:
            logger.error(f"❌ Deepseek API Error: {response.status_code}")
            return None

    except Exception as e:
        logger.error(f"❌ Deepseek summary failed: {e}")
        return None
