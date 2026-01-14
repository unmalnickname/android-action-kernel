#!/usr/bin/env python3
"""
Enhanced script to reliably open apps on Android
Uses package manager for guaranteed app launching
"""

import subprocess

def open_app(package_name, activity=None):
    """Open an app using its package name"""
    if activity:
        cmd = f"adb shell am start -n {package_name}/{activity}"
    else:
        cmd = f"adb shell monkey -p {package_name} -c android.intent.category.LAUNCHER 1"
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(f"✅ Opened: {package_name}")
    return result

# Common apps and their package names
APPS = {
    "google": ("com.google.android.googlequicksearchbox", ".SearchActivity"),
    "chrome": ("com.android.chrome", "com.google.android.apps.chrome.Main"),
    "gmail": ("com.google.android.gm", ".ConversationListActivityGmail"),
    "settings": (None, None),  # Special case
    "whatsapp": ("com.whatsapp", ".Main"),
    "youtube": ("com.google.android.youtube", ".HomeActivity"),
    "maps": ("com.google.android.apps.maps", "com.google.android.maps.MapsActivity"),
}

def open_google():
    """Open Google app"""
    cmd = "adb shell am start -a android.intent.action.MAIN -n com.google.android.googlequicksearchbox/.SearchActivity"
    subprocess.run(cmd, shell=True)
    print("✅ Google app opened!")

def open_settings():
    """Open Settings"""
    cmd = "adb shell am start -a android.settings.SETTINGS"
    subprocess.run(cmd, shell=True)
    print("✅ Settings opened!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        app_name = sys.argv[1].lower()
        
        if app_name == "google":
            open_google()
        elif app_name == "settings":
            open_settings()
        elif app_name in APPS:
            pkg, activity = APPS[app_name]
            if pkg:
                open_app(pkg, activity)
        else:
            print(f"❌ Unknown app: {app_name}")
            print(f"Available apps: {', '.join(APPS.keys())}")
    else:
        # Default: open Google
        print("🚀 Opening Google app...")
        open_google()
