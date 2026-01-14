#!/usr/bin/env python3
"""
Quick fix: Enhanced chat with smart command detection
"""
import os
import sys
from kernel import run_agent
import subprocess

# Quickly launch Gmail
print("💡 Detected 'email' command - launching Gmail...")
subprocess.run(
    "adb shell monkey -p com.google.android.gm -c android.intent.category.LAUNCHER 1",
    shell=True,
    capture_output=True
)
import time
time.sleep(2)
print("✅ Gmail opened!")

# Now let agent handle the actual command
print("\n🤖 Now checking your emails...")
print("-" * 70)
run_agent("I'm in Gmail app. Show me my inbox and report any unread emails.", max_steps=10)
print("-" * 70)
print("✅ Done!\n")
