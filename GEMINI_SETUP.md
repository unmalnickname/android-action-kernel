# Android Action Kernel - Gemini API Setup Guide

## Prerequisites

✅ **Python 3.10+** - Check with `python3 --version`  
✅ **Android Device or Emulator** - USB debugging enabled  
✅ **ADB (Android Debug Bridge)** - Installed and in PATH  
✅ **Gemini API Key** - Get from [Google AI Studio](https://aistudio.google.com/app/apikey)

---

## Quick Setup

### 1. Install ADB (if not already installed)

```bash
brew install android-platform-tools  # macOS
```

Verify installation:
```bash
adb version
```

### 2. Connect Your Android Device

**Enable USB Debugging:**
- Go to Settings → About Phone
- Tap "Build Number" 7 times to enable Developer Options
- Go to Settings → Developer Options
- Enable "USB Debugging"

**Connect via USB and verify:**
```bash
adb devices
# Should show: List of devices attached
#              <device-id>    device
```

### 3. Install Python Dependencies

```bash
cd /Users/nova_corp/.gemini/antigravity/scratch/android-action-kernel
pip install -r requirements.txt
```

### 4. Set Gemini API Key

**Get your API key:**
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key
3. Copy the key

**Set the environment variable:**
```bash
export GEMINI_API_KEY="your-api-key-here"
```

To make it permanent, add to `~/.zshrc`:
```bash
echo 'export GEMINI_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

---

## Running Your First Agent

### Test 1: Basic Goal

```bash
python3 kernel.py
```

When prompted, enter a simple goal:
```
Go to home screen
```

You should see:
- 👀 Scanning Screen...
- 🧠 Thinking...
- 💡 Decision: Going to home screen
- 🏠 Going Home

### Test 2: Programmatic Usage

Create a test script `test_agent.py`:

```python
from kernel import run_agent

# Simple navigation test
run_agent("Open Settings", max_steps=5)
```

Run it:
```bash
python3 test_agent.py
```

---

## Example Use Cases

### 1. App Navigation
```python
run_agent("Open WhatsApp and go to my most recent chat")
```

### 2. Multi-App Workflow
```python
run_agent("Open Gmail, download the latest attachment, then open the Files app")
```

### 3. Form Filling
```python
run_agent("Open the invoice app and fill in today's date")
```

---

## Troubleshooting

### "No devices found"
- Ensure USB debugging is enabled
- Reconnect USB cable
- Run `adb kill-server && adb start-server`

### "GEMINI_API_KEY not set"
- Verify: `echo $GEMINI_API_KEY`
- Re-export the variable in your current terminal session

### "Could not capture screen"
- Device screen must be unlocked
- Some apps block accessibility services
- Try on home screen first

---

## Model Configuration

Default model: `gemini-2.0-flash-exp` (fast, capable)

To change the model, edit `kernel.py`:
```python
MODEL = "gemini-1.5-pro"  # More capable but slower
```

Available models:
- `gemini-2.0-flash-exp` - Fast, good for most tasks
- `gemini-1.5-pro` - Most capable, slower
- `gemini-1.5-flash` - Balanced speed/quality

---

## Next Steps

1. ✅ Test basic navigation
2. Try automating a common workflow on your device
3. Explore the logistics example from the README
4. Build custom automation for your specific use case

For advanced usage and examples, see the main [README.md](README.md).
