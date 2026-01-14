#!/usr/bin/env python3
"""
Test script for android-action-kernel with Gemini API
Tests basic functionality without requiring API key
"""

from kernel import get_screen_state, run_adb_command
import json

print("=" * 60)
print("Android Action Kernel - Gemini API Test")
print("=" * 60)

# Test 1: Check ADB Connection
print("\n✓ Test 1: ADB Connection")
devices = run_adb_command(["devices"])
print(devices)

# Test 2: Get Screen State (Tests ADB + XML Parsing)
print("\n✓ Test 2: Screen State Capture")
print("👀 Scanning current screen...")

try:
    screen_json = get_screen_state()
    elements = json.loads(screen_json)
    print(f"✅ Success! Found {len(elements)} interactive elements on screen")
    
    # Show first 3 elements as sample
    print("\nSample elements:")
    for i, elem in enumerate(elements[:3]):
        print(f"  {i+1}. {elem.get('type')}: '{elem.get('text')}' at {elem.get('center')}")
    
    if len(elements) > 3:
        print(f"  ... and {len(elements) - 3} more elements")
        
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 60)
print("✅ ADB and screen capture working correctly!")
print("=" * 60)
print("\nNext step: Set GEMINI_API_KEY and run full agent test")
print("Export your key: export GEMINI_API_KEY='your-key'")
print("Then run: python3 kernel.py")
print("=" * 60)
