#!/usr/bin/env python3

import os
import sys
import json
from pathlib import Path

import dotenv

dotenv.load_dotenv()
import schedule
import time

from utils.logging_utils import log_to_archive, show_logs
from utils.keywords_utils import KeywordConfig, manage_keywords
from utils.deepseek_utils import summarize_with_deepseek
from utils.telegram_utils import send_to_telegram
from config import ARCHIVE_DIR, CREDENTIALS_FILE
from utils import logger

# ============================================================================
# Configurations
# ============================================================================

TOKEN_FILE = 'token.pickle'

DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# from dotenv load schedule time or default to 08:00
SCHEDULE_TIME = os.getenv('SCHEDULE_TIME', '08:00')

# gmail
from utils.gmail_services import fetch_emails_by_keyword, get_gmail_service, search_emails, get_email_content

# ============================================================================
# main
# ============================================================================


def run_daily_task():
    logger.info("=" * 60)
    logger.info("🚀 Starting daily task")
    logger.info("=" * 60)

    try:
        keyword_config = KeywordConfig()
        keyword_config.list_keywords()
        service = get_gmail_service()
        emails = fetch_emails_by_keyword(service, keyword_config)

        if not emails:
            logger.warning("Did not find any emails matching the keywords.")
            log_to_archive("daily_task", False,
                           "Did not find any emails matching the keywords.")
            return

        logger.info(f"✅ Found {len(emails)} emails to process.")

        for email in emails:
            print(f"Processing email: {email['subject']}-date:{email['date']}")
            keyword_name = email.get('keyword', 'unknown')
            logger.info(f"\Processing: {keyword_name}")
            logger.info(f"Subject: {email['subject']}")

            subject_name = f"{keyword_name} - {email['subject'][:50]}"  # For better Telegram display

            # summarize with Deepseek
            summary = summarize_with_deepseek(email, subject_name)
            if not summary:
                logger.error(
                    f"❌ Failed to generate summary for: {subject_name}")
                log_to_archive(keyword_name, False, None,
                               "Failed to generate summary")
                continue

            # send to Telegram
            if send_to_telegram(summary, keyword_name):
                log_to_archive(keyword_name, True, summary[:500])
            else:
                log_to_archive(keyword_name, False, summary[:500],
                               "Failed to send to Telegram")

        logger.info("\n" + "=" * 60)
        logger.info("✅ Task completed!")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ Error executing daily task: {e}")
        import traceback
        logger.error(traceback.format_exc())
        log_to_archive("daily_task", False, None, str(e))


# ============================================================================
# Scheduler and CLI
# ============================================================================


def schedule_tasks():
    schedule.every().day.at(SCHEDULE_TIME).do(run_daily_task)

    logger.info(f"📅 Set daily task to run at {SCHEDULE_TIME}")
    logger.info("⏳ Waiting to run scheduled tasks...\n")

    while True:
        # print(f"Time now: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        schedule.run_pending()
        time.sleep(59)


def manual_run():
    logger.info("🔧 Manual run mode")
    run_daily_task()


def show_stats():
    logger.info("📊 Showing archive statistics:")
    logger.info("=" * 60)

    archive_files = Path(ARCHIVE_DIR).glob("*.jsonl")

    for archive_file in archive_files:
        task_name = archive_file.stem
        with open(archive_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        success_count = sum(1 for line in lines
                            if json.loads(line).get('success'))
        total_count = len(lines)

        logger.info(f"{task_name}: {success_count}/{total_count} successful")

    logger.info("=" * 60)


def main():
    logger.info("=" * 60)
    logger.info("LINGUIST List mail summarizer")
    logger.info("=" * 60)

    if not DEEPSEEK_API_KEY:
        logger.error("❌ DEEPSEEK_API_KEY is not set")
        sys.exit(1)

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.warning(
            "⚠️  Telegram config is missing. Messages will not be sent.")

    if not os.path.exists(CREDENTIALS_FILE):
        logger.error("❌ Missing credentials.json")
        sys.exit(1)

    if len(sys.argv) > 1:
        mode = sys.argv[1]
        if mode == '--test':
            logger.info("Testing mode: Running daily task once.")
            manual_run()
        elif mode == '--logs':
            logger.info("Showing logs:")
            show_logs()
        elif mode == '--stats':
            show_stats()
        elif mode == '--keywords':
            manage_keywords()
        else:
            logger.warning(f"❌ Unknown mode: {mode}")
    else:
        logger.info("Running in scheduled mode.")
        schedule_tasks()
        # run_daily_task()  # For testing, run once immediately


if __name__ == '__main__':
    main()
