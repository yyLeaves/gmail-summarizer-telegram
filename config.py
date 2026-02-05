import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOGS_DIR = os.path.join(BASE_DIR, 'logs')
LOG_FILE = os.path.join(LOGS_DIR, 'linguist_summarizer.log')
ARCHIVE_DIR = os.path.join(LOGS_DIR, 'archive')
CONFIG_FILE = os.path.join(BASE_DIR, 'keywords_config.json')
CREDENTIALS_FILE = 'credentials.json'

PORT_NUMBER = 10467  # Port for OAuth2 local server

for directory in [LOGS_DIR, ARCHIVE_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

TARGET_LANGUAGE = "CHINESE"  # Default target language for summaries
