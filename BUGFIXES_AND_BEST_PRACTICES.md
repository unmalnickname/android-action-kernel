# Android Action Kernel - Bug Fixes & Best Practices

## Critical Bug Fix Applied

### Issue: Device Not Responding to Commands

**Problem**: The original `kernel.py` code contained typos in the keyevent constants that prevented home/back button actions from executing on the device.

**Location**: `kernel.py` lines 59 and 63

**Bug**:
```python
# ❌ INCORRECT (Original Code)
run_adb_command(["shell", "input", "keyevent", "KEYWORDS_HOME"])  # Line 59
run_adb_command(["shell", "input", "keyevent", "KEYWORDS_BACK"])  # Line 63
```

**Fix**:
```python
# ✅ CORRECT (Fixed Code)
run_adb_command(["shell", "input", "keyevent", "KEYEVENT_HOME"])  # Line 59
run_adb_command(["shell", "input", "keyevent", "KEYEVENT_BACK"])  # Line 63
```

**Impact**: 
- Commands were failing silently
- Agent appeared to be working but device showed no response
- Visual loop behavior when trying to navigate

---

## Best Practices for Reliable App Launching

### Method 1: Visual Navigation (AI Agent)
**Use Case**: Complex workflows requiring UI interaction

```python
from kernel import run_agent
run_agent("Open Shopper app and accept the next batch", max_steps=15)
```

**Pros**: 
- Can navigate within apps
- Handles complex multi-step workflows
- Adapts to UI changes

**Cons**:
- May not find app icon if not on current home screen page
- Slower than direct launch
- Requires API calls

---

### Method 2: Direct Package Launch (Recommended for Simple App Opening)
**Use Case**: Reliably opening apps by package name

```bash
# Using ADB directly
adb shell monkey -p com.instacart.shopper -c android.intent.category.LAUNCHER 1

# Or using the helper script
python3 open_app.py shopper
```

**Pros**:
- Always works if app is installed
- Fast and reliable
- No AI API calls needed

**Cons**:
- Requires knowing package name
- Can't navigate within app

---

### Method 3: Intent-Based Launch
**Use Case**: Opening specific app activities

```bash
# Open Google Search
adb shell am start -a android.intent.action.MAIN -n com.google.android.googlequicksearchbox/.SearchActivity

# Open Settings
adb shell am start -a android.settings.SETTINGS
```

**Pros**:
- Opens specific screens within apps
- Very reliable
- Fast

**Cons**:
- Requires knowledge of package and activity names

---

## Finding Package Names

To find an app's package name:

```bash
# List all installed packages
adb shell pm list packages

# Search for specific app (e.g., "shopper")
adb shell pm list packages | grep -i shopper
```

**Common App Package Names**:
- **Instacart Shopper**: `com.instacart.shopper`
- **Google**: `com.google.android.googlequicksearchbox`
- **Chrome**: `com.android.chrome`
- **Gmail**: `com.google.android.gm`
- **WhatsApp**: `com.whatsapp`
- **YouTube**: `com.google.android.youtube`
- **Maps**: `com.google.android.apps.maps`

---

## Verification Steps

### 1. Test ADB Connection
```bash
adb devices
# Should show: R5CX152AX4N     device
```

### 2. Test Simple Command
```bash
# Wake screen and go home
adb shell input keyevent KEYEVENT_WAKEUP
adb shell input keyevent KEYEVENT_HOME
```

### 3. Test App Launch
```bash
# Open Settings (always works)
adb shell am start -a android.settings.SETTINGS
```

### 4. Test Screen Capture
```bash
python3 test_setup.py
# Should show: "✅ Success! Found X interactive elements"
```

### 5. Test AI Agent
```bash
export GEMINI_API_KEY="your-key"
python3 kernel.py
# Enter goal: "Go to home screen"
```

---

## Troubleshooting Guide

### Issue: "No devices found"
**Solutions**:
1. Enable USB debugging in Developer Options
2. Reconnect USB cable
3. Run: `adb kill-server && adb start-server`
4. Check for authorization popup on device

### Issue: "Agent loops repeatedly"
**Cause**: Can't find target element on screen

**Solutions**:
1. Use direct package launch instead
2. Ensure app icon is on current home screen page
3. Increase `max_steps` parameter
4. Add more specific goal description

### Issue: "Commands execute but device doesn't respond"
**Cause**: Likely the KEYWORDS_HOME/KEYWORDS_BACK typo bug

**Solution**: 
1. Check `kernel.py` lines 59 and 63
2. Ensure it says `KEYEVENT_HOME` not `KEYWORDS_HOME`
3. Same for `KEYEVENT_BACK` not `KEYWORDS_BACK`

### Issue: "Screen is locked"
**Solution**:
```bash
# Unlock screen first
adb shell input keyevent KEYEVENT_WAKEUP
adb shell input keyevent 82  # Menu key to unlock
```

---

## Helper Scripts Created

### `test_setup.py`
Tests ADB connection and screen capture without requiring API key

```bash
python3 test_setup.py
```

### `open_app.py`
Reliably opens apps by package name

```bash
python3 open_app.py google
python3 open_app.py settings
```

### `open_google.py`
Example script for AI agent usage

```bash
python3 open_google.py
```

---

## Recommended Workflow

**For Simple App Opening**:
```bash
python3 open_app.py [app-name]
```

**For Complex Automation**:
```python
from kernel import run_agent

# Multi-step workflow
run_agent("""
    Open Shopper app,
    check for available batches,
    accept the highest paying batch
""", max_steps=20)
```

**For Testing**:
```bash
# 1. Test connection
python3 test_setup.py

# 2. Test simple command
adb shell am start -a android.settings.SETTINGS

# 3. Test AI agent
export GEMINI_API_KEY="your-key"
python3 kernel.py
```

---

## Code Quality Checks

Before deploying changes to `kernel.py`:

1. **Verify keyevent constants**:
   - Search for `KEYWORDS_` (should be `KEYEVENT_`)
   - All keyevent references should use proper Android constants

2. **Test all action types**:
   ```python
   # Test each action type
   execute_action({"action": "tap", "coordinates": [540, 1200]})
   execute_action({"action": "type", "text": "test"})
   execute_action({"action": "home"})
   execute_action({"action": "back"})
   execute_action({"action": "wait"})
   ```

3. **Verify ADB commands**:
   - Test each `run_adb_command()` call manually first
   - Ensure commands work from terminal before automating

---

## Integration with Gemini API

The code has been successfully modified to use Gemini API instead of OpenAI:

- **Model**: `gemini-2.0-flash-exp`
- **Environment Variable**: `GEMINI_API_KEY`
- **JSON Mode**: Enabled via `response_mime_type: "application/json"`

**Setup**:
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

---

## Summary

**What Was Fixed**:
1. ✅ Typo in `KEYWORDS_HOME` → `KEYEVENT_HOME`
2. ✅ Typo in `KEYWORDS_BACK` → `KEYEVENT_BACK`
3. ✅ Added reliable app launching methods
4. ✅ Created helper scripts for common tasks

**Best Practices Going Forward**:
1. Use direct package launch for simple app opening
2. Use AI agent for complex workflows requiring navigation
3. Always test ADB commands manually first
4. Verify device connection before running automation
5. Check for typos in Android constant names

**Project Location**: `/Users/nova_corp/.gemini/antigravity/scratch/android-action-kernel`
