# Chat UI for Android Agent

## Interactive Chat Interface

Control your Android device through natural language conversation with the AI agent.

### Features

✅ **Natural Language Commands** - Talk to your device like a human  
✅ **Real-time Execution** - See actions happen immediately  
✅ **Screen Analysis** - Check what's visible on screen  
✅ **Command History** - Track what you've asked  
✅ **Gemini-Powered** - Uses Gemini 2.0 Flash for intelligent decisions

---

## Quick Start

### 1. Ensure Gemini API Key is Set
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

### 2. Launch Chat UI
```bash
cd /Users/nova_corp/.gemini/antigravity/scratch/android-action-kernel
python3 chat.py
```

### 3. Start Giving Commands!
```
You: Open Shopper app
🤖 Agent: Executing 'Open Shopper app'...
✅ Command completed!

You: Go to Profile section
🤖 Agent: Executing 'Go to Profile section'...
✅ Command completed!
```

---

### 🧠 Context Awareness (NEW!)
The chat now knows what app is currently open!
- **Auto-Detection**: Knows if you're in Shopper, YouTube, etc.
- **Smart Switching**: "Currently in Shopper, switching to YouTube..."
- **Contextual Commands**: Agent knows "Go to Profile" means *Shopper* profile if you're in that app.

### ⚡ Smart App Launching
Now supports direct launch for:
- **Social**: YouTube, X (Twitter), WhatsApp
- **Tools**: Settings, Chrome, Gmail, Camera, Maps, Waze
- **Work**: Shopper, Expo Go, Comet

Command examples:
- `open x` / `open twitter`
- `open waze`
- `open expo`
- `open camera`

---

## Example Commands

### Context-Aware Navigation
```
You: open shopper
ℹ️  Currently in Unknown App, switching to Shopper...
🚀 Launching Shopper directly...
✅ Shopper opened!

You: go to profile
🤖 Agent: Executing 'go to profile' (Currently in: Shopper)...
```

### Direct App Switching
```
You: open youtube
🚀 Launching YouTube directly...
✅ YouTube opened!
```

### UI Interaction
```
You: Tap the Accept Batch button
You: Scroll down to see more options
You: Fill in the form with my details
```

### Multi-Step Workflows
```
You: Check if there are batches available, and if so, accept the highest paying one
You: Navigate to earnings, scroll to weekly total, screenshot it
You: Open WhatsApp, find John's chat, send "Hello"
```

### Information Gathering
```
You: What do you see on the screen?
You: Is there a Submit button visible?
You: Read the batch payment amount
```

---

## Special Commands

| Command | Description |
|---------|-------------|
| `/help` | Show help message |
| `/screen` | Analyze current screen elements |
| `/quit` | Exit chat |

### `/screen` Example
```
You: /screen

📱 Current Screen Analysis:
Found 41 interactive elements:

  [✓] ViewGroup       'Click'
  [✓] TextView        'Looking for batches...'
  [✓] Button          'Accept Batch'
  ... and 38 more elements
```

---

## Chat UI Features

### 🎯 Smart Context Understanding
The agent remembers you're in an app and can navigate within it:
```
You: Open Shopper app
✅ Done

You: Now go to settings
🤖 Agent knows you mean "Shopper app settings" not device settings
```

### 📊 Real-time Feedback
See exactly what the agent is doing:
```
🤖 Agent: Executing 'Go to Profile'...
----------------------------------------------------------------------
--- Step 1 ---
👀 Scanning Screen...
🧠 Thinking...
💡 Decision: Tapping on the Account button
👉 Tapping: (1257, 2969)
----------------------------------------------------------------------
✅ Command completed!
```

### 🔄 Error Recovery
If something goes wrong, try again or refine:
```
You: Tap the submit button
❌ Error: Couldn't find submit button

You: /screen
📱 [Shows all available buttons]

You: Tap the 'Send' button at bottom right
✅ Command completed!
```

---

## Advanced Usage

### Conditional Logic
```
You: If there's a batch available, accept it. Otherwise, wait 30 seconds.
```

### Complex Workflows
```
You: Open the invoice in Shopper app, take the total amount, 
     then open calculator and multiply it by 0.85
```

### Data Extraction
```
You: Look at all batch payments on screen and tell me which one is highest
```

---

## How It Works

```
┌─────────────┐
│  You Type   │ "Go to Profile"
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│   Chat UI       │ Receives command
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  Gemini Agent   │ Analyzes command + screen state
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  ADB Commands   │ tap (1257, 2969)
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  Your Device    │ Profile opens!
└─────────────────┘
```

---

## Tips for Best Results

### ✅ DO:
- Be specific: "Tap the green Accept button"
- Mention location: "Tap the button at the bottom"
- Provide context: "In the Shopper app, go to..."

### ❌ DON'T:
- Be too vague: "Do something"
- Assume visual understanding: "Tap the icon" (specify text/location)
- Rush: Give agent time to complete before next command

---

## Troubleshooting

### Chat won't start
**Check API key:**
```bash
echo $GEMINI_API_KEY
# Should output your key
```

### Device not responding
**Check connection:**
```bash
adb devices
# Should show your device
```

### Agent can't find elements
**Use `/screen` command:**
```
You: /screen
# See exactly what elements are available
```

---

## Customization

Edit `chat.py` to customize:

### Change max steps
```python
run_agent(user_input, max_steps=20)  # Default: 15
```

### Add custom shortcuts
```python
if user_input.lower() == "batch":
    user_input = "Check for batches and accept the highest paying one"
```

### Add logging
```python
with open("agent_log.txt", "a") as f:
    f.write(f"{timestamp}: {user_input}\n")
```

---

## Integration with Other Tools

### Use with smart launcher
```bash
# Terminal 1: Launch app if needed
python3 smart_launch.py shopper

# Terminal 2: Start chat
python3 chat.py
You: Navigate to earnings
```

### Combine with scripts
```bash
# Pre-position to a screen, then chat
python3 goto_profile.py

# Now chat from profile screen
python3 chat.py
You: Update my availability to weekdays only
```

---

## Summary

**What You Get:**
- 💬 Natural language control of Android device
- 🤖 Powered by Gemini 2.0 Flash AI
- 📱 Real-time screen analysis
- ✅ Immediate execution and feedback
- 🔄 Multi-step workflow support

**Quick Start:**
```bash
export GEMINI_API_KEY="your-key"
python3 chat.py
```

**That's it!** Start chatting with your device! 🎉
