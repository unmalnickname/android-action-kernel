"""
App Registry Module - Discovers and manages installed apps on the device.
"""
import os
import json
import subprocess
from typing import Dict, List, Optional
from datetime import datetime

# Storage path
MEMORY_DIR = os.path.join(os.path.dirname(__file__), "memory")
APP_REGISTRY_FILE = os.path.join(MEMORY_DIR, "app_registry.json")

# Common app name mappings (package -> friendly name)
KNOWN_APPS = {
    "com.google.android.youtube": "YouTube",
    "com.android.chrome": "Chrome",
    "com.google.android.gm": "Gmail",
    "com.google.android.apps.maps": "Maps",
    "com.whatsapp": "WhatsApp",
    "com.instagram.android": "Instagram",
    "com.facebook.katana": "Facebook",
    "com.twitter.android": "X",
    "com.spotify.music": "Spotify",
    "com.netflix.mediaclient": "Netflix",
    "com.amazon.mShop.android.shopping": "Amazon",
    "com.google.android.apps.photos": "Google Photos",
    "com.google.android.calendar": "Google Calendar",
    "com.google.android.contacts": "Contacts",
    "com.android.settings": "Settings",
    "com.android.camera": "Camera",
    "com.sec.android.app.camera": "Camera",
    "com.google.android.googlequicksearchbox": "Google",
    "com.google.android.apps.messaging": "Messages",
    "com.samsung.android.messaging": "Messages",
    "com.instacart.shopper": "Instacart Shopper",
    "host.exp.exponent": "Expo Go",
    "com.slack": "Slack",
    "com.discord": "Discord",
    "com.tiktok.android": "TikTok",
    "com.snapchat.android": "Snapchat",
    "com.linkedin.android": "LinkedIn",
    "com.uber.driver": "Uber Driver",
    "com.ubercab": "Uber",
    "com.waze": "Waze",
}

def _ensure_memory_dir():
    if not os.path.exists(MEMORY_DIR):
        os.makedirs(MEMORY_DIR)

def scan_installed_apps() -> Dict[str, str]:
    """
    Scans the device for all installed apps.
    Returns dict of {package_name: friendly_name}
    """
    apps = {}
    
    try:
        # Get list of installed packages
        result = subprocess.run(
            ["adb", "shell", "pm", "list", "packages"],
            capture_output=True, text=True, timeout=30
        )
        
        packages = []
        for line in result.stdout.strip().split('\n'):
            if line.startswith("package:"):
                package = line.replace("package:", "").strip()
                packages.append(package)
        
        print(f"📱 Found {len(packages)} installed packages")
        
        # Map to friendly names
        for package in packages:
            if package in KNOWN_APPS:
                apps[package] = KNOWN_APPS[package]
            else:
                # Generate a friendly name from package
                # e.g., "com.example.myapp" -> "Myapp"
                parts = package.split(".")
                name = parts[-1].replace("_", " ").title()
                apps[package] = name
        
        # Save to registry
        save_app_registry(apps)
        
        return apps
    except Exception as e:
        print(f"❌ Error scanning apps: {e}")
        return {}

def save_app_registry(apps: Dict[str, str]):
    """Save the app registry to disk."""
    _ensure_memory_dir()
    
    registry = {
        "last_scan": datetime.now().isoformat(),
        "app_count": len(apps),
        "apps": apps
    }
    
    with open(APP_REGISTRY_FILE, 'w') as f:
        json.dump(registry, f, indent=2)

def load_app_registry() -> Dict[str, str]:
    """Load the app registry from disk."""
    if os.path.exists(APP_REGISTRY_FILE):
        try:
            with open(APP_REGISTRY_FILE, 'r') as f:
                registry = json.load(f)
                return registry.get("apps", {})
        except:
            return {}
    return {}

def get_app_package(app_name: str) -> Optional[str]:
    """
    Find the package name for a given app name.
    Searches the registry for matches.
    """
    apps = load_app_registry()
    
    if not apps:
        apps = scan_installed_apps()
    
    app_name_lower = app_name.lower()
    
    # Exact match first
    for package, name in apps.items():
        if name.lower() == app_name_lower:
            return package
    
    # Partial match
    for package, name in apps.items():
        if app_name_lower in name.lower() or app_name_lower in package.lower():
            return package
    
    return None

def is_app_installed(app_name: str) -> bool:
    """Check if an app is installed on the device."""
    return get_app_package(app_name) is not None

def get_launchable_apps() -> List[Dict]:
    """Get list of apps that can be launched with friendly names."""
    apps = load_app_registry()
    
    if not apps:
        apps = scan_installed_apps()
    
    # Return sorted list of known apps
    launchable = []
    for package, name in apps.items():
        if package in KNOWN_APPS:
            launchable.append({
                "name": name,
                "package": package,
                "quick_launch": True
            })
    
    return sorted(launchable, key=lambda x: x["name"])

def get_registry_stats() -> Dict:
    """Get statistics about the app registry."""
    if os.path.exists(APP_REGISTRY_FILE):
        try:
            with open(APP_REGISTRY_FILE, 'r') as f:
                registry = json.load(f)
                return {
                    "last_scan": registry.get("last_scan", "Never"),
                    "total_apps": registry.get("app_count", 0),
                    "known_apps": len([p for p in registry.get("apps", {}) if p in KNOWN_APPS])
                }
        except:
            pass
    return {"last_scan": "Never", "total_apps": 0, "known_apps": 0}

def smart_launch_app(app_name: str) -> bool:
    """
    Attempts to launch an app by name.
    Returns True if successfully launched, False if not found.
    """
    package = get_app_package(app_name)
    
    if package:
        try:
            subprocess.run(
                f"adb shell monkey -p {package} -c android.intent.category.LAUNCHER 1",
                shell=True, capture_output=True, timeout=10
            )
            print(f"🚀 Launched {app_name} ({package})")
            return True
        except Exception as e:
            print(f"❌ Failed to launch {app_name}: {e}")
            return False
    else:
        print(f"❓ App '{app_name}' not found in registry")
        return False


if __name__ == "__main__":
    print("📱 App Registry Module")
    print("=" * 50)
    
    # Scan for apps
    print("\n🔍 Scanning installed apps...")
    apps = scan_installed_apps()
    
    # Show stats
    stats = get_registry_stats()
    print(f"\n📊 Registry Stats:")
    print(f"   Total Apps: {stats['total_apps']}")
    print(f"   Known Apps: {stats['known_apps']}")
    print(f"   Last Scan: {stats['last_scan'][:19]}")
    
    # Show launchable apps
    print(f"\n🚀 Quick-Launch Apps:")
    for app in get_launchable_apps()[:10]:
        print(f"   • {app['name']}")
    
    # Test lookup
    print(f"\n🔎 Testing lookups:")
    for test in ["Chrome", "YouTube", "WhatsApp", "Unknown App"]:
        pkg = get_app_package(test)
        status = "✅ " + pkg if pkg else "❌ Not found"
        print(f"   {test}: {status}")
