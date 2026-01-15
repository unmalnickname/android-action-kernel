#!/usr/bin/env python3
"""
Wireless ADB Connection Manager
Automatically connects to Android device over Wi-Fi
"""

import subprocess
import re
import time

def run_adb(args: list) -> tuple:
    """Run ADB command and return (success, output)"""
    try:
        result = subprocess.run(
            ["adb"] + args,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)

def get_device_ip() -> str:
    """Get device IP address from wlan0 interface"""
    success, output = run_adb(["shell", "ip", "addr", "show", "wlan0"])
    if not success:
        return None
    
    # Extract IP from output like "inet 192.168.1.100/24"
    match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', output)
    if match:
        return match.group(1)
    return None

def is_wireless_connected() -> bool:
    """Check if already connected wirelessly"""
    success, output = run_adb(["devices"])
    if not success:
        return False
    # Check for IP:port pattern (e.g., 192.168.1.100:5555)
    return bool(re.search(r'\d+\.\d+\.\d+\.\d+:\d+\s+device', output))

def setup_wireless_adb(port: int = 5555) -> tuple:
    """
    Setup wireless ADB connection.
    Returns (success, message)
    
    Steps:
    1. Check if already wireless
    2. Get device IP
    3. Enable tcpip mode
    4. Connect wirelessly
    5. Verify connection
    """
    
    # Already wireless?
    if is_wireless_connected():
        return True, "✅ Already connected wirelessly"
    
    # Check USB connection first
    success, output = run_adb(["devices"])
    if "device" not in output or "unauthorized" in output:
        return False, "❌ No USB device found. Please connect via USB first."
    
    # Get device IP
    ip = get_device_ip()
    if not ip:
        return False, "❌ Could not get device IP. Is Wi-Fi enabled?"
    
    print(f"📱 Device IP: {ip}")
    
    # Enable TCP/IP mode
    print(f"🔧 Enabling TCP/IP on port {port}...")
    success, output = run_adb(["tcpip", str(port)])
    if not success:
        return False, f"❌ Failed to enable TCP/IP: {output}"
    
    time.sleep(2)  # Wait for device to restart ADB in TCP mode
    
    # Connect wirelessly
    print(f"📡 Connecting to {ip}:{port}...")
    success, output = run_adb(["connect", f"{ip}:{port}"])
    if "connected" not in output.lower() and "already" not in output.lower():
        return False, f"❌ Failed to connect: {output}"
    
    time.sleep(1)
    
    # Verify
    if is_wireless_connected():
        return True, f"✅ Connected wirelessly to {ip}:{port}"
    else:
        return False, "❌ Connection verification failed"

def disconnect_wireless() -> tuple:
    """Disconnect wireless ADB"""
    success, output = run_adb(["disconnect"])
    return success, "🔌 Disconnected" if success else f"❌ {output}"

if __name__ == "__main__":
    print("🌐 Android Wireless ADB Setup")
    print("-" * 40)
    
    success, message = setup_wireless_adb()
    print(message)
    
    if success:
        print("\n💡 You can now unplug the USB cable!")
        print("   To disconnect: python3 wireless.py --disconnect")
    else:
        print("\n💡 Tips:")
        print("   1. Make sure phone is connected via USB")
        print("   2. Ensure phone and PC are on same Wi-Fi")
        print("   3. USB debugging must be enabled")
