import os
from datetime import datetime
import json
from pathlib import Path
import logging

from config import LOG_FILE, LOGS_DIR, ARCHIVE_DIR


def setup_logging():
    # Setup directories
    Path(LOGS_DIR).mkdir(exist_ok=True)
    Path(ARCHIVE_DIR).mkdir(exist_ok=True)

    logger = logging.getLogger('linguist_summarizer')
    logger.setLevel(logging.DEBUG)

    logger.handlers.clear()

    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Log format
    formatter = logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s',
                                  datefmt='%Y-%m-%d %H:%M:%S')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def get_summary_logger(keyword_name):
    """Setup a separate logger for daily summaries"""
    today_str = datetime.now().strftime("%Y-%m-%d")
    summary_dir = os.path.join(LOGS_DIR, "summaries")
    os.makedirs(summary_dir, exist_ok=True)

    log_file = os.path.join(summary_dir, f"{today_str}.log")

    # Unique logger name per day
    logger_id = f"summary_{today_str}"
    s_logger = logging.getLogger(logger_id)

    if not s_logger.handlers:
        s_logger.setLevel(logging.INFO)
        # Only file handler for summaries
        fh = logging.FileHandler(log_file, encoding='utf-8')
        fmt = logging.Formatter(
            '%(asctime)s - [%(keyword)s] - \n%(message)s\n' + '-' * 50)
        fh.setFormatter(fmt)
        s_logger.addHandler(fh)
        # Forbid propagation to avoid duplicate logs
        s_logger.propagate = False

    return s_logger


def log_to_archive(task_name, success, summary, error=None):
    archive_file = os.path.join(ARCHIVE_DIR, f"{task_name}.jsonl")

    record = {
        "timestamp": datetime.now().isoformat(),
        "task": task_name,
        "success": success,
        "summary": summary,
        "error": error
    }

    with open(archive_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(record, ensure_ascii=False) + '\n')


def show_logs():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            print(f.read())
    else:
        print("❌ The log file does not exist.")
