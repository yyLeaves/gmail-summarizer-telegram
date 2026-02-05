#!/bin/bash

# LINGUIST Bot Quick Start Script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "==========================================================="
echo "  LINGUIST List Daily Email Summarizer"
echo "==========================================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install it first."
    exit 1
fi

# Check Dependencies
echo "📦 Checking dependencies..."
# Added 'openai' for DeepSeek and 'dotenv' for env management
REQUIRED_MODULES=("google" "openai" "requests" "dotenv")

for module in "${REQUIRED_MODULES[@]}"; do
    if ! python3 -c "import $module" 2>/dev/null; then
        echo "⚠️  Missing module: $module"
        echo "Please run: pip install -r requirements.txt"
        exit 1
    fi
done
echo "✅ All dependencies installed."
echo ""

# Check Config Files
echo "🔐 Checking configuration..."

if [ ! -f "credentials.json" ]; then
    echo "❌ Missing credentials.json"
    echo "Please download the OAuth credentials from Google Cloud Console."
    exit 1
fi
echo "✅ Found credentials.json"

# Check Environment Variables
if [ -z "$DEEPSEEK_API_KEY" ]; then
    echo "⚠️  DEEPSEEK_API_KEY is not set."
    echo "Please run: export DEEPSEEK_API_KEY='your-key'"
    read -p "Do you want to continue? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

if [ -z "$TELEGRAM_BOT_TOKEN" ] || [ -z "$TELEGRAM_CHAT_ID" ]; then
    echo "⚠️  Telegram configuration missing."
    echo "Run following to set them:"
    echo "  export TELEGRAM_BOT_TOKEN='...'"
    echo "  export TELEGRAM_CHAT_ID='...'"
fi

echo ""
echo "==========================================================="
echo " Select Running Mode:"
echo "==========================================================="
echo ""
echo "1️⃣  Test Mode (Run once now)"
echo "2️⃣  Daemon Mode (Schedule daily)"
echo "3️⃣  Show Logs"
echo "4️⃣  Exit"
echo ""

read -p "Selection (1-4): " choice

case $choice in
    1)
        echo ""
        echo "🔧 Running test..."
        # Using main.py as per our previous structure
        python3 main.py --test
        ;;
    2)
        echo ""
        echo "⏳ Starting daemon..."
        echo "Note: Press Ctrl+C to stop, or run in background using:"
        echo "  nohup python3 main.py > /dev/null 2>&1 &"
        echo ""
        python3 main.py
        ;;
    3)
        echo ""
        # Updated log name to match your Linguist log
        if [ -f "logs/linguist_summarizer.log" ]; then
            echo "Displaying latest logs (Ctrl+C to exit):"
            tail -f logs/linguist_summarizer.log
        else
            echo "❌ No log file found. Please run the script first."
        fi
        ;;
    4)
        echo "Goodbye!"
        exit 0
        ;;
    *)
        echo "❌ Invalid option"
        exit 1
        ;;
esac