import os
import pickle

from . import logger
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.api_core.exceptions import GoogleAPIError
import google.auth
from google.oauth2 import service_account
import requests
from datetime import datetime, timedelta
import base64

from config import CREDENTIALS_FILE, PORT_NUMBER

GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


def get_gmail_service():
    creds = None
    TOKEN_FILE = os.getenv('TOKEN_FILE', 'token.pickle')
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, GMAIL_SCOPES)
            creds = flow.run_local_server(port=PORT_NUMBER)

        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)

    try:
        if creds.expired:
            creds.refresh(Request())
    except Exception as e:
        logger.warning(
            f"⚠️  Failed to refresh credentials: {e}, please re-authenticate.")
        os.remove(TOKEN_FILE)
        return get_gmail_service()

    from googleapiclient.discovery import build
    return build('gmail', 'v1', credentials=creds)


def search_emails(service, query):
    try:
        results = service.users().messages().list(userId='me',
                                                  q=query).execute()
        return results.get('messages', [])
    except GoogleAPIError as e:
        logger.error(f"❌ Failed to search emails: {e}")
        return []


def get_email_content(service, message_id):
    try:
        message = service.users().messages().get(userId='me',
                                                 id=message_id,
                                                 format='full').execute()

        headers = message['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'),
                       'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'),
                      'Unknown')
        date = next((h['value'] for h in headers if h['name'] == 'Date'), '')

        body = extract_body(message['payload'])

        return {
            'subject': subject,
            'sender': sender,
            'date': date,
            'body': body
        }
    except Exception as e:
        logger.error(f"❌ Failed to read email: {e}")
        return None


def extract_body(payload):
    body = ""

    if 'parts' in payload:
        for part in payload['parts']:
            mime_type = part['mimeType']

            if mime_type == 'text/plain' or mime_type == 'text/html':
                try:
                    data = part['body'].get('data', '')
                    if data:
                        text = base64.urlsafe_b64decode(data).decode('utf-8')
                        body += text + "\n"
                except Exception as e:
                    logger.warning(f"⚠️  Failed to extract body part: {e}")
    else:
        try:
            data = payload['body'].get('data', '')
            if data:
                body = base64.urlsafe_b64decode(data).decode('utf-8')
        except Exception as e:
            logger.warning(f"⚠️  Failed to decode email body: {e}")

    return body


def fetch_emails_by_keyword(service, keyword_config):
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y/%m/%d')

    emails = []
    for keyword in keyword_config.get_enabled_keywords():
        query_parts = []

        if keyword.get('from'):
            query_parts.append(f'from:{keyword["from"]}')

        for pattern in keyword.get('patterns', []):
            query_parts.append(f'subject:{pattern}')

        query_parts.append(f'after:{yesterday}')

        query = ' '.join(query_parts)
        logger.info(f"🔍 Searching keywords '{keyword['name']}': {query}")

        messages = search_emails(service, query)

        if not messages:
            logger.info(f"⚠️  No emails found for keyword '{keyword['name']}'")
        else:
            logger.info(
                f"✅ Found {len(messages)} emails for keyword '{keyword['name']}'"
            )
            for message_id in messages[:1]:
                email = get_email_content(service, message_id['id'])
                if email:
                    email['keyword'] = keyword['name']
                    emails.append(email)
            emails.append(email)

    return emails
