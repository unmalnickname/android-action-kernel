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

# Check ADB connection (with Tailscale support)
echo "🔍 Checking device connection..."

# Try Tailscale wireless connection first if configured
if [ -n "$TAILSCALE_DEVICE_IP" ]; then
    echo "🌐 Tailscale configured: $TAILSCALE_DEVICE_IP"
    
    # Check if already connected
    if adb devices | grep -q "$TAILSCALE_DEVICE_IP"; then
        echo "✅ Already connected via Tailscale"
    else
        echo "📡 Connecting via Tailscale..."
        adb connect "$TAILSCALE_DEVICE_IP:5555" 2>/dev/null
        sleep 2
    fi
fi

# Check if any device is connected
if ! adb devices | grep -q "device$"; then
    echo "❌ No Android device connected!"
    echo ""
    if [ -n "$TAILSCALE_DEVICE_IP" ]; then
        echo "Tailscale connection failed. Please check:"
        echo "  1. Tailscale is running on both devices"
        echo "  2. Wireless debugging is enabled on your phone"
        echo "  3. Your TAILSCALE_DEVICE_IP is correct in config.sh"
    else
        echo "Please either:"
        echo "  1. Connect your device via USB + enable USB debugging"
        echo "  2. Set TAILSCALE_DEVICE_IP in config.sh for wireless"
    fi
    echo ""
    exit 1
fi

echo "✅ Device connected"
echo ""

# Check for voice mode
VOICE_FLAG=""
if [ "$1" = "--voice" ] || [ "$1" = "-v" ]; then
    echo "🎤 Starting in Voice Mode"
    VOICE_FLAG="--voice"
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Launch chat
python3 chat.py $VOICE_FLAG
