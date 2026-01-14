# UI Navigation Guide - Android Action Kernel

## Understanding UI Control

The AI agent can control any app's UI by:

### 1. **Reading the Screen** 👀
```python
from kernel import get_screen_state
import json

# Get all interactive elements on current screen
screen_json = get_screen_state()
elements = json.loads(screen_json)

# Example output:
# [
#   {"text": "Accept Batch", "center": [540, 1200], "clickable": true},
#   {"text": "Look for batches", "center": [540, 800], "clickable": true},
#   ...
# ]
```

### 2. **Reasoning About Actions** 🧠
The agent sends the screen context to Gemini API:
```
Goal: "Accept the next batch"
Screen Elements: [Accept Batch button at (540, 1200), ...]

Gemini decides: "I should tap the 'Accept Batch' button at coordinates (540, 1200)"
```

### 3. **Executing Actions** 🤖
The agent executes via ADB:
```python
# Tap button
adb shell input tap 540 1200

# Type text
adb shell input text "Hello%sWorld"  # %s = space

# Swipe (for scrolling)
adb shell input swipe 540 1500 540 500 300  # swipe up
```

---

## Practical Examples

### Example 1: Simple Button Tap
```python
from kernel import run_agent

# Open app and tap a button
run_agent("Open Shopper app and tap the 'Look for batches' button", max_steps=10)
```

**What happens:**
1. Launches Shopper app
2. Scans screen for buttons
3. Finds "Look for batches" button
4. Gets coordinates (e.g., [540, 800])
5. Taps it: `adb shell input tap 540 800`

---

### Example 2: Multi-Step Navigation
```python
run_agent("""
    In the Shopper app:
    1. Check if any batches are available
    2. If yes, tap the batch with highest payment
    3. Review the batch details
    4. Tap 'Accept'
""", max_steps=20)
```

**What happens:**
1. Scans screen, finds batch list
2. Reads payment amounts from text elements
3. Identifies highest one
4. Taps that batch
5. Waits for details screen
6. Finds and taps "Accept" button

---

### Example 3: Form Filling
```python
run_agent("""
    Go to Settings → Profile → Edit
    Change phone number to: 555-1234
    Tap Save
""", max_steps=15)
```

**What happens:**
1. Taps Settings icon
2. Finds "Profile" text and taps
3. Finds "Edit" button and taps
4. Finds phone number input field
5. Taps field to focus
6. Types: `adb shell input text "555-1234"`
7. Finds "Save" button and taps

---

### Example 4: Conditional Logic
```python
run_agent("""
    Check the Shopper app screen.
    If there's a batch available, accept it.
    If not, wait 10 seconds and check again.
""", max_steps=10)
```

**What happens:**
- Agent analyzes current screen state
- Gemini makes decision based on what it sees
- Executes appropriate action (accept batch OR wait)

---

## Available Actions

The agent can perform these actions:

| Action | Example | ADB Command |
|--------|---------|-------------|
| **Tap** | Tap button at (540, 1200) | `adb shell input tap 540 1200` |
| **Type** | Type "hello world" | `adb shell input text "hello%sworld"` |
| **Home** | Go to home screen | `adb shell input keyevent KEYEVENT_HOME` |
| **Back** | Press back button | `adb shell input keyevent KEYEVENT_BACK` |
| **Swipe** | Scroll down | `adb shell input swipe 540 1500 540 500` |
| **Wait** | Wait for loading | `time.sleep(2)` |
| **Done** | Task complete | Exit |

---

## Live Demo: Navigating Shopper App

### Step 1: Set API Key
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

### Step 2: Open Shopper App
```bash
python3 open_app.py
# Shopper app should now be open on device
```

### Step 3: Let AI Navigate
```bash
python3 navigate_shopper.py
```

Or interactively:
```bash
python3 kernel.py
# Enter goal: "Look at the screen and tap the 'Click' button if you see it"
```

---

## How to See What the Agent Sees

Want to see the screen data the agent uses?

```bash
python3 test_setup.py
```

Example output:
```
✅ Success! Found 32 interactive elements on screen

Sample elements:
  1. ViewGroup: 'Click' at [720, 1765]
  2. TextView: 'Looking for batches...' at [388, 1765]
  3. TextView: 'Estimated 15-30 min to see a batch' at [629, 2059]
```

This is EXACTLY what the agent sees and can interact with!

---

## Real-World Workflow Examples

### 1. Batch Acceptance Automation
```python
# Accept highest paying batch automatically
run_agent("""
    Monitor the Shopper app.
    When a batch appears with payment over $50,
    immediately accept it.
""", max_steps=25)
```

### 2. Navigation Within App
```python
# Navigate through multiple screens
run_agent("""
    From the home screen:
    1. Tap 'Earnings'
    2. Scroll down to see weekly total
    3. Go back to home
""", max_steps=15)
```

### 3. Data Entry
```python
# Fill out forms automatically
run_agent("""
    In the incident report form:
    - Set date to today
    - Type description: "Customer was not home"
    - Tap Submit
""", max_steps=12)
```

---

## Best Practices

### ✅ DO:
- Be specific about what you want ("Tap the green Accept button")
- Set reasonable `max_steps` (10-20 for most tasks)
- Test on non-critical workflows first
- Use descriptive goals

### ❌ DON'T:
- Make goals too vague ("Do something")
- Set `max_steps` too low (agent will timeout)
- Run on production data without testing
- Assume agent can see images/icons (it reads text/accessibility data)

---

## Debugging UI Navigation

### Agent keeps tapping wrong button?
**Fix**: Be more specific
```python
# ❌ Vague
run_agent("Accept the order")

# ✅ Specific
run_agent("Tap the green 'Accept Batch' button at the bottom of the screen")
```

### Agent can't find an element?
**Fix**: Check what it can see
```bash
# See current screen elements
python3 -c "from kernel import get_screen_state; print(get_screen_state())"
```

### Agent loops infinitely?
**Fix**: Add exit condition
```python
run_agent("Tap Accept button. If not found, mark task as done.", max_steps=5)
```

---

## Advanced: Custom Actions

You can extend the agent with custom actions:

```python
# In kernel.py, add to execute_action():

elif act_type == "scroll_down":
    print("📜 Scrolling Down")
    run_adb_command(["shell", "input", "swipe", "540", "1500", "540", "500", "300"])

elif act_type == "long_press":
    x, y = action.get("coordinates")
    print(f"👆 Long Press: ({x}, {y})")
    run_adb_command(["shell", "input", "swipe", str(x), str(y), str(x), str(y), "1000"])
```

---

## Summary

**UI Control Flow**:
```
Your Goal → AI Agent → Screen Analysis → Action Decision → ADB Command → Device
```

**Key Points**:
1. Agent reads accessibility tree (all buttons, text, inputs)
2. Gemini decides what to tap based on your goal
3. ADB executes precise tap/type/swipe commands
4. Loop continues until goal achieved or max_steps reached

**Try it now**:
```bash
export GEMINI_API_KEY="your-key"
python3 navigate_shopper.py
```

The agent will analyze your Shopper app screen and interact with it intelligently! 🎉
