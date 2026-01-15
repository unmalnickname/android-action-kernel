#!/bin/bash

# Android Agent Dashboard Launcher
echo "🚀 Starting Web Dashboard..."
echo "📱 Monitor at: http://localhost:5000"
echo "----------------------------------------"

cd "$(dirname "$0")" || exit
python3 dashboard/server.py
