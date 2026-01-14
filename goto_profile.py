#!/usr/bin/env python3
"""
Navigate to Profile - Smart version
Only launches app if not already open
"""
from kernel import run_agent
import subprocess

def is_shopper_running():
    """Check if Shopper app is currently active"""
    result = subprocess.run(
        ["adb", "shell", "dumpsys", "window", "windows"],
        capture_output=True,
        text=True
    )
    return "com.instacart.shopper" in result.stdout

print("🔍 Checking if Shopper app is running...")
if not is_shopper_running():
    print("🚀 Launching Shopper app...")
    subprocess.run(
        "adb shell monkey -p com.instacart.shopper -c android.intent.category.LAUNCHER 1",
        shell=True,
        capture_output=True
    )
    import time
    time.sleep(2)  # Wait for app to open
else:
    print("✅ Shopper app already running - skipping launch")

print("\n🎯 Navigating to Profile section...")
print("="*60)

run_agent("""
    I'm in the Instacart Shopper app.
    Find and tap the Profile or Account button.
    It's likely in the bottom navigation bar.
""", max_steps=10)

print("="*60)
print("✅ Navigation complete!")
