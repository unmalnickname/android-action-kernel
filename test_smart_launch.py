
import sys
import os

# Add current dir to path
sys.path.insert(0, '.')

from chat import smart_execute
from app_registry import get_app_package

print("🧪 Testing Smart Launch Integration")
print("="*40)

# Test 1: Simple open command (should return True)
cmd1 = "open chrome"
print(f"\n1. Testing '{cmd1}'...")
result1 = smart_execute(cmd1)
print(f"   Result: {result1} (Expected: True)")

# Test 2: Complex command (should return False)
cmd2 = "open chrome and search for AI"
print(f"\n2. Testing '{cmd2}'...")
result2 = smart_execute(cmd2)
print(f"   Result: {result2} (Expected: False)")

# Test 3: Unknown app (should return False)
cmd3 = "open flibberflabber"
print(f"\n3. Testing '{cmd3}'...")
result3 = smart_execute(cmd3)
print(f"   Result: {result3} (Expected: False)")

# Test 4: Registry lookup verification
print(f"\n4. Verifying Registry Lookup...")
pkg = get_app_package("Chrome")
print(f"   Chrome Package: {pkg}")
