#!/usr/bin/env python3
"""
Diagnostic script to check ADB state and screen perception
Parsed in Python to avoid shell pipe issues
"""
import subprocess
import json
import sys

# Import functions from kernel (ignoring configured check for now)
try:
    from kernel import get_screen_state
except ImportError:
    print("❌ Could not import kernel.py")
    sys.exit(1)

print("="*60)
print("🔍 DIAGNOSTICS")
print("="*60)

# Check mCurrentFocus
print("\n1. Checking Current Focus:")
try:
    # Run simple command without pipes
    result = subprocess.run(
        ["adb", "shell", "dumpsys", "window", "windows"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"   ❌ ADB Command Failed: {result.stderr}")
    else:
        # Search for mCurrentFocus in output
        found_focus = False
        for line in result.stdout.split('\n'):
            if "mCurrentFocus" in line:
                print(f"   ✅ Raw Focus Line: {line.strip()}")
                found_focus = True
        
        if not found_focus:
            print("   ⚠️  'mCurrentFocus' not found in dumpsys output")
            # Print first 10 lines to see what we got
            print("   First 10 lines of output:")
            print('\n'.join(result.stdout.split('\n')[:10]))

except Exception as e:
    print(f"   ❌ Exception: {e}")

# Check Screen State
print("\n2. Checking Screen Perception:")
try:
    screen_json = get_screen_state()
    if "Error" in screen_json:
        print(f"   ❌ Screen Dump Error: {screen_json}")
    else:
        elements = json.loads(screen_json)
        print(f"   ✅ Successfully parsed {len(elements)} elements")
        
        if len(elements) == 0:
            print("   ⚠️  Parsed 0 elements - Screen might be empty or locked")
        else:
            print("\n   Sample Elements (First 5):")
            for i, elem in enumerate(elements[:5]):
                text = elem.get('text', '')
                desc = elem.get('content-desc', '')
                label = text if text else desc
                print(f"   - Type: {elem.get('class', elem.get('type'))}")
                print(f"     Label: '{label}'")
                print(f"     Bounds: {elem.get('bounds', elem.get('center'))}")
                print("")

except Exception as e:
    print(f"   ❌ Exception verifying screen: {e}")

print("\n" + "="*60)
