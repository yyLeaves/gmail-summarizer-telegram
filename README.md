# LINGUIST Summarizer - Extensible Email Aggregation System

**Automatically summarize emails from multiple sources using Deepseek AI and send notifications to Telegram.**

---

## ✨ Overview

This is a complete, production-ready email summarization system that:
- ✅ Fetches emails from Gmail daily
- ✅ Supports unlimited keywords/sources
- ✅ Uses Deepseek AI for cheaper summaries  
- ✅ Sends summaries to Telegram
- ✅ Maintains complete logs and statistics
- ✅ Provides both CLI and web-based configuration

---

## 🚀 Quick Start (5 Minutes)

### 1. Get API Credentials

```bash
# Deepseek API Key
Visit: https://platform.deepseek.com

# Telegram Bot Token
Message @BotFather on Telegram → /newbot

# Telegram Chat ID
Message @userinfobot on Telegram

# Google OAuth Credentials
Visit: https://console.cloud.google.com
Enable Gmail API → Download OAuth credentials as credentials.json
```

### 2. Configure Environment

```bash
export DEEPSEEK_API_KEY="sk-..."
export TELEGRAM_BOT_TOKEN="..."
export TELEGRAM_CHAT_ID="..."
```

### 3. Run Web Configuration Interface

```bash
# Option A: Local version (no server needed)
open config.html
```

### 4. Test

```bash
python3 linguist_summarizer.py --test
```

### 5. Deploy

```bash
# Background daemon (runs daily at 08:00)
nohup python3 linguist_summarizer.py > /dev/null 2>&1 &

# Or use macOS launchd for auto-start
# See: com.user.linguist.summarizer.plist.template
```

---

## 🛠️ Troubleshooting Guide

If you encounter issues, please refer to the following tables to diagnose and fix them.

### 1. Authentication & Permissions (Google OAuth)

| Issue | Error Code | Root Cause | Solution |
| --- | --- | --- | --- |
| **Invalid Request** | `400: redirect_uri_mismatch` | Port in code does not match Google Console | 1. Hardcode `port=8080` in code.<br>

<br>2. Add `http://127.0.0.1:8080/` to Google Console. |
| **Access Denied** | `403: access_denied` | Test user not added | Add your Gmail to "Test Users" in the Google Console OAuth Consent Screen. |
| **API Disabled** | `403: Gmail API has not been used` | Gmail API service is turned off | Click the link in the error message and click the blue **"ENABLE"** button. |

### 2. Message Delivery (Telegram Bot)

| Issue | Error Description | Common Cause | Solution |
| --- | --- | --- | --- |
| **Chat Not Found** | `400: chat not found` | Missing permissions or wrong ID | 1. Send `/start` to the Bot.<br>

<br>2. Use `getUpdates` to confirm the real ID (include the minus sign). |
| **Bad Request** | `400: can't parse entities` | Summary contains illegal HTML characters | Use `html.escape(summary)` to wrap the AI content. |
| **Message Empty** | `400: message text is empty` | DeepSeek returned an empty response | Add a check: `if not summary: return` before sending. |

## 📦 Core Files

### Web Interface
- **`config.html`** (26KB) - Standalone configuration interface
  - No server needed
  - Works offline
  - Stores config in browser localStorage
  - Can export .env file

### Configuration
- **`keywords_config.json`** - Keyword definitions (auto-created)
- **`.env`** - Environment variables (create manually or download from web UI)

### Utilities
- **`start.sh`** - Quick launcher script
- **`com.user.linguist.summarizer.plist.template`** - macOS auto-start config
- **`requirements.txt`** - Python dependencies

---

## 🎯 Core Features

### 1. Multi-Keyword Support
Add unlimited keywords to monitor multiple email sources:

```bash
python3 linguist_summarizer.py --keywords

# Add new keyword interactively:
# Name: Academic Conferences
# Patterns: Conference,Workshop,Symposium
# From: (leave empty for any sender)
# Description: Academic announcements
```

### 2. Complete Logging System
- Real-time log: `logs/linguist_summarizer.log`
- Per-keyword archives: `logs/archive/{keyword}.jsonl`
- JSON-formatted for easy parsing
- Automatic success/error tracking


### 4. Web Configuration Interface
**Local version** (`config.html`):
- Open directly in browser
- No server needed
- Offline operation
- Browser-based storage

**Server version** (`web_server.py`):
- Real-time log viewing
- Direct server file modification
- Execution statistics
- RESTful API endpoints



---

## 📋 Command Reference

### Main Script
```bash
python3 main.py              # Daemon mode (scheduled)
python3 main.py --test       # Test run
python3 main.py --logs       # Show logs
python3 main.py --stats      # Show statistics
python3 main.py --keywords   # Manage keywords
```


---

## 🎨 Web Interface

### Two Versions

**Local Version** (config.html):
- ✅ No dependencies
- ✅ Works offline
- ✅ Instant access
- ❌ Can't view live logs

### Three Tabs

1. **🔑 API Keys**
   - Configure Deepseek, Telegram, schedule
   - Save, export, download .env

2. **🏷️ Keywords**
   - Add/remove/enable/disable keywords
   - View all configured keywords
   - Load defaults

3. **📊 Logs**
   - View statistics
   - Check recent errors
   - Read main log

---


## 🔧 Configuration Examples

### Example 1: Academic Conference Tracking
```json
{
  "name": "Academic Conferences",
  "patterns": ["Conference", "Workshop", "Call for Papers"],
  "from": "",
  "enabled": true,
  "description": "Academic conference announcements"
}
```

### Example 2: Specific Mailing List
```json
{
  "name": "ACL Forum",
  "patterns": ["ACL", "Proceedings"],
  "from": "acl@example.com",
  "enabled": true,
  "description": "ACL and NLP discussions"
}
```

### Example 3: Job Board
```json
{
  "name": "Job Opportunities",
  "patterns": ["Job", "Position", "Hiring"],
  "from": "",
  "enabled": true,
  "description": "Research positions and jobs"
}
```


---


## 📚 Usage Scenarios

### Scenario 1: Multi-List Monitoring
Monitor 5+ mailing lists simultaneously with automatic summarization:
```bash
# Add each list as a keyword
python3 main.py --keywords
# Add: LINGUIST, ACL Forum, NLP Research, etc.
```

### Scenario 2: Research Topic Tracking
Track specific topics across multiple sources:
```bash
# Add keywords for different research areas
# Examples: "Machine Learning", "NLP", "Computer Vision"
```

### Scenario 3: Job Market Intelligence
Automatically collect and summarize job postings:
```bash
# Enable "Job Opportunities" keyword
# Get daily digest of hiring in your field
```

---

## 🐛 Troubleshooting

### Issue: Gmail Authentication Fails
```bash
# Delete and redo OAuth
rm token.pickle
python3 main.py --test
```

### Issue: Port 8888 Already in Use
```bash
# Use different port
python3 web_server.py 9999
```

### Issue: No Telegram Messages
- Check TELEGRAM_BOT_TOKEN is correct
- Ensure Chat ID is valid
- Verify bot has permission to send

### Issue: Log Files Too Large
```bash
# Delete old archives (older than 30 days)
find logs/archive -name "*.jsonl" -mtime +30 -delete

# Or compress
gzip logs/linguist_summarizer.log
```

---

## 📈 Performance

- Script memory: ~50MB
- Log size per month: ~50MB (with 1 email/day)
- API calls per run: 1-10 (depending on keywords)
- Cost per month: $0.02-0.10 (Deepseek pricing)

---

## 📖 Documentation Files

- **README.md** (this file) - Complete project overview
- **keywords_config.json** - Keyword configuration
- **config.html** - Web configuration interface
- **web_server.py** - Web server with API

---

## 🤝 Integration Examples

### With cron (Linux/macOS)
```bash
# Daily at 8 AM
0 8 * * * /path/to/main.py
```

### With Docker
```dockerfile
FROM python:3.9
RUN pip install google-auth-oauthlib google-auth-httplib2 \
    google-api-python-client anthropic requests schedule
COPY . /app
WORKDIR /app
CMD ["python3", "main.py"]
```

### With systemd (Linux)
```ini
[Unit]
Description=LINGUIST Summarizer
After=network.target

[Service]
Type=simple
User=username
ExecStart=/usr/bin/python3 /path/to/main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## 📊 Architecture

```
Gmail API
    ↓
main.py (fetch emails by keyword)
    ↓
Deepseek API (summarize)
    ↓
Telegram Bot API (send notification)
    ↓
Local logs (JSON archive + main log)
    ↓
log_analyzer.py (query & analyze)
    ↓
config.html / web_server.py (UI)
```

---


## 📜 License

MIT License - Free for personal and commercial use

---

Enjoy automatic email summarization! 🚀
