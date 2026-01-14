#!/bin/bash
# Quick start script for Android Agent Chat

echo "🚀 Starting Android Agent Chat..."
echo ""

# Load API Keys from config
if [ -f "config.sh" ]; then
    source config.sh
fi

# Check which provider is configured
if [ "$AI_PROVIDER" = "openrouter" ]; then
    echo "🖼️  Vision Mode: OpenRouter + Qwen2.5-VL"
    if [ -z "$OPENROUTER_API_KEY" ] || [ "$OPENROUTER_API_KEY" = "your-openrouter-api-key-here" ]; then
        echo "❌ Error: OPENROUTER_API_KEY not set!"
        echo ""
        echo "Please edit config.sh and add your OpenRouter API key:"
        echo "  export OPENROUTER_API_KEY='your-api-key'"
        echo ""
        echo "Get a free key at: https://openrouter.ai"
        echo ""
        exit 1
    fi
    echo "✅ OpenRouter API key found"
else
    echo "📝 Text Mode: LangDB + UI-TARS"
    if [ -z "$LANGDB_API_KEY" ]; then
        echo "❌ Error: LANGDB_API_KEY not set!"
        exit 1
    fi
    echo "✅ LangDB API key found"
fi

# Check ADB connection
echo "🔍 Checking device connection..."
if ! adb devices | grep -q "device$"; then
    echo "❌ No Android device connected!"
    echo ""
    echo "Please:"
    echo "  1. Connect your device via USB"
    echo "  2. Enable USB debugging"
    echo "  3. Run: adb devices"
    echo ""
    exit 1
fi

echo "✅ Device connected"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Launch chat
python3 chat.py
