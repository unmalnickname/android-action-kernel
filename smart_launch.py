#!/usr/bin/env python3
"""
Smart app launcher - checks if app is already running before launching
"""

import subprocess
import json

def get_current_app():
    """Get the package name of currently focused app"""
    result = subprocess.run(
        ["adb", "shell", "dumpsys", "window", "windows", "|", "grep", "-E", "mCurrentFocus"],
        shell=True,
        capture_output=True,
        text=True
    )
    # Example output: mCurrentFocus=Window{...com.instacart.shopper/...}
    output = result.stdout
    if "com.instacart.shopper" in output:
        return "com.instacart.shopper"
    return None

def is_app_running(package_name):
    """Check if an app is currently running"""
    current = get_current_app()
    return current == package_name

def launch_app_if_needed(package_name, app_name="the app"):
    """Only launch app if it's not already in focus"""
    if is_app_running(package_name):
        print(f"✅ {app_name} is already running - skipping launch")
        return False
    else:
        print(f"🚀 Launching {app_name}...")
        subprocess.run(
            f"adb shell monkey -p {package_name} -c android.intent.category.LAUNCHER 1",
            shell=True,
            capture_output=True
        )
        print(f"✅ {app_name} launched")
        return True

# Example usage
if __name__ == "__main__":
    import sys
    
    APPS = {
        "shopper": ("com.instacart.shopper", "Instacart Shopper"),
        "google": ("com.google.android.googlequicksearchbox", "Google"),
        "chrome": ("com.android.chrome", "Chrome"),
    }
    
    app_key = sys.argv[1] if len(sys.argv) > 1 else "shopper"
    
    if app_key in APPS:
        pkg, name = APPS[app_key]
        launch_app_if_needed(pkg, name)
    else:
        print(f"❌ Unknown app: {app_key}")
        print(f"Available: {', '.join(APPS.keys())}")
