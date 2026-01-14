# Optimization: Skip App Launch if Already Running

## Problem
Every time you run a script, it launches the app again even if it's already open, which wastes time and disrupts the current screen state.

## Solution
Check if the app is already running before launching it.

---

## Method 1: Check Current Focused App

```python
import subprocess

def is_app_running(package_name):
    """Check if app is currently in focus"""
    result = subprocess.run(
        ["adb", "shell", "dumpsys", "window", "windows"],
        capture_output=True,
        text=True
    )
    return package_name in result.stdout

# Example usage
if not is_app_running("com.instacart.shopper"):
    # Launch the app
    subprocess.run("adb shell monkey -p com.instacart.shopper -c android.intent.category.LAUNCHER 1", shell=True)
else:
    print("App already running - skipping launch")
```

---

## Method 2: Use the Smart Launcher

We've created a helper script that does this automatically:

```bash
# This will only launch if not already running
python3 smart_launch.py shopper
```

The script checks first, then only launches if needed:
```
✅ Instacart Shopper is already running - skipping launch
```

Or if not running:
```
🚀 Launching Instacart Shopper...
✅ Instacart Shopper launched
```

---

## Updated Scripts

All navigation scripts have been updated to check before launching:

### ✅ `goto_profile.py`
```python
# Now checks if app is running first
if not is_shopper_running():
    # Launch app
else:
    # Skip launch, proceed directly to navigation
```

### ✅ `smart_launch.py`
Standalone utility for smart app launching:
```bash
python3 smart_launch.py shopper  # Only launches if needed
python3 smart_launch.py google   # Works for any app
```

---

## Benefits

1. **⚡ Faster** - No unnecessary app restarts
2. **🎯 Preserves State** - Doesn't reset your current position in the app
3. **🔄 Seamless** - Agent can continue from where you are
4. **💡 Smart** - Only launches when actually needed

---

## Example Workflow

**Before (inefficient):**
```bash
python3 open_app.py shopper      # Launches app
python3 goto_profile.py          # Launches app AGAIN
```

**After (optimized):**
```bash
python3 smart_launch.py shopper  # Launches app
python3 goto_profile.py          # Detects app running, navigates directly
```

---

## Testing

Test the detection:
```bash
# 1. Open Shopper app manually on device
# 2. Run this
python3 smart_launch.py shopper
# Should output: "✅ Instacart Shopper is already running - skipping launch"
```

---

## How It Works

Uses `dumpsys window` to check currently focused window:

```bash
adb shell dumpsys window windows | grep mCurrentFocus
# Output: mCurrentFocus=Window{...com.instacart.shopper/...}
```

If the package name appears in the output, the app is running and focused.

---

## Integration with AI Agent

Your agent scripts now automatically:
1. ✅ Check if target app is running
2. ✅ Skip launch if already open
3. ✅ Navigate directly to desired section
4. ✅ Report status ("already running" vs "launching")

**Result**: Faster, smarter automation! 🚀
