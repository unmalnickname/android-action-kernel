import requests
import os
import time
import subprocess
import json
import base64
import hashlib
import signal
import sys
from typing import Dict, Any, List, Optional, Tuple
from openai import OpenAI
import sanitizer

# --- CONFIGURATION ---
ADB_PATH = "adb"
SCREEN_DUMP_PATH = "/sdcard/window_dump.xml"
LOCAL_DUMP_PATH = "window_dump.xml"
SCREENSHOT_PATH = "screen.png"
DASHBOARD_URL = "http://localhost:5000/api/update"

def broadcast_update(status: str = None, screenshot_b64: str = None, log: str = None, action: str = None):
    """Broadcasts updates to the local dashboard if running."""
    data = {}
    if status: data['status'] = status
    if screenshot_b64: data['screenshot'] = screenshot_b64
    if log: data['log'] = log
    if action: data['action'] = action
    
    if not data: return

    try:
        # Fast timeout so we don't block the agent
        requests.post(DASHBOARD_URL, json=data, timeout=0.1)
    except:
        # Dashboard likely not running, ignore
        pass

# Guardrails
MAX_API_RETRIES = 3
API_COOLDOWN_SECONDS = 1
MAX_STUCK_COUNT = 3

# Detect which provider to use
AI_PROVIDER = os.environ.get("AI_PROVIDER", "openrouter")

def get_client_and_model(provider: str) -> Tuple[OpenAI, str, bool]:
    """Returns (client, model_name, vision_enabled) for the given provider."""
    if provider == "openrouter":
        return (
            OpenAI(
                api_key=os.environ.get("OPENROUTER_API_KEY"),
                base_url="https://openrouter.ai/api/v1"
            ),
            "qwen/qwen-2.5-vl-7b-instruct:free",
            True
        )
    else:
        return (
            OpenAI(
                api_key=os.environ.get("LANGDB_API_KEY"),
                base_url="https://api.us-east-1.langdb.ai/v1"
            ),
            "ui-tars-1.5-7b",
            False
        )

# Initialize with primary provider
client, MODEL, VISION_ENABLED = get_client_and_model(AI_PROVIDER)

# Cache screen size
_screen_size_cache: Optional[Tuple[int, int]] = None

# Graceful shutdown handler
_shutdown_requested = False

def signal_handler(signum, frame):
    """Handle CTRL+C gracefully."""
    global _shutdown_requested
    print("\n\n⚠️ Shutdown requested. Cleaning up...")
    _shutdown_requested = True
    # Press Home to leave app in clean state
    subprocess.run([ADB_PATH, "shell", "input", "keyevent", "3"], 
                   capture_output=True, timeout=5)
    print("✅ Cleanup complete. Goodbye!")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def get_screen_size() -> Tuple[int, int]:
    """Get device screen size (width, height). Cached after first call."""
    global _screen_size_cache
    if _screen_size_cache:
        return _screen_size_cache
    
    try:
        result = subprocess.run(
            [ADB_PATH, "shell", "wm", "size"],
            capture_output=True, text=True, timeout=5
        )
        size_str = result.stdout.strip().split(": ")[1]
        width, height = map(int, size_str.split("x"))
        _screen_size_cache = (width, height)
        return (width, height)
    except:
        return (1080, 1920)

def validate_coordinates(x: Any, y: Any) -> Tuple[int, int]:
    """Validates and clamps coordinates to screen bounds."""
    width, height = get_screen_size()
    
    try:
        x = int(x)
        y = int(y)
    except (ValueError, TypeError):
        print(f"⚠️ Invalid coordinates ({x}, {y}), using center")
        return (width // 2, height // 2)
    
    # Clamp to screen bounds
    x = max(0, min(x, width - 1))
    y = max(0, min(y, height - 1))
    
    return (x, y)

def run_adb_command(command: List[str], timeout=20):
    """Executes a shell command via ADB with error handling."""
    try:
        result = subprocess.run([ADB_PATH] + command, capture_output=True, text=True, timeout=timeout)
        if result.stderr and "error" in result.stderr.lower():
            if "could not get idle state" not in result.stderr.lower():
                 print(f"❌ ADB Error: {result.stderr.strip()}")
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        print(f"⚠️ ADB Command Timed Out")
        return ""
    except Exception as e:
        print(f"❌ ADB Execution Error: {e}")
        return ""

def capture_screenshot() -> Tuple[str, str]:
    """Captures a screenshot and returns (base64_image, hash)."""
    run_adb_command(["shell", "screencap", "-p", "/sdcard/screen.png"])
    run_adb_command(["pull", "/sdcard/screen.png", SCREENSHOT_PATH])
    
    if os.path.exists(SCREENSHOT_PATH):
        with open(SCREENSHOT_PATH, "rb") as f:
            data = f.read()
            return base64.b64encode(data).decode("utf-8"), hashlib.md5(data).hexdigest()
    return "", ""

def get_current_app_vision() -> str:
    """Uses vision AI to identify the currently open app from screenshot."""
    if not VISION_ENABLED:
        return "Unknown (vision disabled)"
    
    try:
        screenshot_b64, _ = capture_screenshot()
        if not screenshot_b64:
            return "Unknown (no screenshot)"
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {'role': 'user', 'content': [
                    {'type': 'text', 'text': 'What app is currently open on this Android phone? Reply with ONLY the app name, nothing else.'},
                    {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{screenshot_b64}'}}
                ]}
            ],
            temperature=0.1,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Unknown (error: {e})"

def get_screen_state() -> str:
    """Dumps the current UI XML and returns the sanitized JSON string."""
    run_adb_command(["shell", "uiautomator", "dump", SCREEN_DUMP_PATH])
    run_adb_command(["pull", SCREEN_DUMP_PATH, LOCAL_DUMP_PATH])
    
    if not os.path.exists(LOCAL_DUMP_PATH) or os.path.getsize(LOCAL_DUMP_PATH) == 0:
        return json.dumps([{"text": "Screen capture failed", "type": "Error", "center": [0, 0]}])
        
    try:
        with open(LOCAL_DUMP_PATH, "r", encoding="utf-8") as f:
            xml_content = f.read()
        elements = sanitizer.get_interactive_elements(xml_content)
        return json.dumps(elements, indent=2)
    except Exception as e:
        return json.dumps([{"text": f"Error: {e}", "type": "Error", "center": [0, 0]}])

# --- ERROR RECOVERY SYSTEM ---

def detect_crash() -> tuple:
    """
    Detect if an app has crashed or ANR dialog is showing.
    Returns (is_crashed: bool, crash_type: str, package: str)
    """
    # Capture current screen state
    screen_state = get_screen_state()
    
    # Common crash indicators
    crash_indicators = [
        "has stopped",
        "keeps stopping",
        "isn't responding",
        "ANR",
        "Unfortunately",
        "has crashed",
        "Close app",
        "Wait",
        "App isn't responding"
    ]
    
    for indicator in crash_indicators:
        if indicator.lower() in screen_state.lower():
            # Try to identify the crashed app
            result = run_adb_command(["shell", "dumpsys", "window", "windows"])
            package_match = re.search(r'mCurrentFocus.*?(\w+\.\w+[\.\w+]*)', result)
            package = package_match.group(1) if package_match else "unknown"
            return (True, indicator, package)
    
    return (False, "", "")

def force_stop_app(package: str) -> bool:
    """Force stop an app by package name"""
    print(f"🛑 Force stopping: {package}")
    run_adb_command(["shell", "am", "force-stop", package])
    time.sleep(1)
    return True

def clear_crash_dialog() -> bool:
    """Clear any crash/ANR dialog by pressing buttons"""
    # Try clicking "Close app" or "OK" button
    run_adb_command(["shell", "input", "keyevent", "KEYCODE_ENTER"])
    time.sleep(0.5)
    # Also try pressing Back as fallback
    run_adb_command(["shell", "input", "keyevent", "KEYCODE_BACK"])
    return True

def recover_from_crash(package: str, retry_goal: str = None) -> bool:
    """
    Attempt to recover from an app crash.
    
    Strategy:
    1. Clear the crash dialog
    2. Force stop the app
    3. Wait and relaunch
    4. Optionally retry the goal
    """
    print("🔧 Attempting crash recovery...")
    
    # Step 1: Clear dialog
    clear_crash_dialog()
    time.sleep(1)
    
    # Step 2: Force stop
    force_stop_app(package)
    time.sleep(2)
    
    # Step 3: Relaunch (if we know the package)
    if package and package != "unknown":
        print(f"🔄 Relaunching: {package}")
        run_adb_command([
            "shell", "monkey", "-p", package, 
            "-c", "android.intent.category.LAUNCHER", "1"
        ])
        time.sleep(3)
        
        # Verify recovery
        is_crashed, _, _ = detect_crash()
        if not is_crashed:
            print("✅ Recovery successful!")
            return True
        else:
            print("❌ Still crashed after recovery attempt")
            return False
    
    return True

# Recovery tracking
_recovery_attempts = 0
MAX_RECOVERY_ATTEMPTS = 3

def check_and_recover() -> bool:
    """
    Check for crash and attempt recovery.
    Returns True if no crash or recovery succeeded, False if giving up.
    """
    global _recovery_attempts
    
    is_crashed, crash_type, package = detect_crash()
    
    if not is_crashed:
        _recovery_attempts = 0  # Reset counter on success
        return True
    
    print(f"⚠️ Crash detected: '{crash_type}' in {package}")
    _recovery_attempts += 1
    
    if _recovery_attempts > MAX_RECOVERY_ATTEMPTS:
        print(f"❌ Max recovery attempts ({MAX_RECOVERY_ATTEMPTS}) reached. Giving up.")
        broadcast_update(status="Error: Crash", log=f"❌ Unrecoverable crash in {package}")
        _recovery_attempts = 0
        return False
    
    print(f"🔄 Recovery attempt {_recovery_attempts}/{MAX_RECOVERY_ATTEMPTS}")
    return recover_from_crash(package)



def execute_action(action: Dict[str, Any]) -> bool:
    """Executes the action decided by the LLM. Returns True if goal achieved."""
    act_type = action.get("action")
    width, height = get_screen_size()
    
    if act_type in ["tap", "click"]:
        coords = action.get("coordinates") or action.get("coordinate")
        if coords:
            x, y = validate_coordinates(coords[0], coords[1])
            print(f"👉 Tapping: ({x}, {y})")
            run_adb_command(["shell", "input", "tap", str(x), str(y)])
        else:
            print("⚠️ No coordinates provided for tap action")
        
    elif act_type == "type":
        text = action.get("text", "")
        if text:
            text_encoded = text.replace(" ", "%s")
            print(f"⌨️ Typing: {text}")
            run_adb_command(["shell", "input", "text", text_encoded])
        else:
            print("⚠️ No text provided for type action")
        
    elif act_type == "home":
        print("🏠 Going Home")
        run_adb_command(["shell", "input", "keyevent", "3"])
        
    elif act_type == "back":
        print("🔙 Going Back")
        run_adb_command(["shell", "input", "keyevent", "4"])
        
    elif act_type == "scroll":
        direction = action.get("direction", "down")
        print(f"📜 Scrolling {direction}")
        
        cx, cy = width // 2, height // 2
        scroll_dist = height // 3
        
        if direction == "down":
            run_adb_command(["shell", "input", "swipe", str(cx), str(cy + scroll_dist), str(cx), str(cy - scroll_dist), "500"])
        elif direction == "up":
            run_adb_command(["shell", "input", "swipe", str(cx), str(cy - scroll_dist), str(cx), str(cy + scroll_dist), "500"])
        elif direction == "left":
            run_adb_command(["shell", "input", "swipe", str(width - 100), str(cy), str(100), str(cy), "500"])
        elif direction == "right":
            run_adb_command(["shell", "input", "swipe", str(100), str(cy), str(width - 100), str(cy), "500"])

    elif act_type == "enter":
        print("↵ Pressing Enter")
        run_adb_command(["shell", "input", "keyevent", "66"])
        
    elif act_type == "long_press":
        coords = action.get("coordinates") or action.get("coordinate")
        if coords:
            x, y = validate_coordinates(coords[0], coords[1])
            print(f"👆 Long Pressing: ({x}, {y})")
            run_adb_command(["shell", "input", "swipe", str(x), str(y), str(x), str(y), "1000"])

    elif act_type == "wait":
        print("⏳ Waiting...")
        time.sleep(2)
        
    elif act_type == "click_text":
        text = action.get("text")
        print(f"🔍 Looking for text: '{text}'...")
        coords = _find_text_on_screen(text)
        if coords:
            x, y = validate_coordinates(coords[0], coords[1])
            print(f"👉 Tapping text '{text}' at ({x}, {y})")
            run_adb_command(["shell", "input", "tap", str(x), str(y)])
        else:
            print(f"⚠️ Could not find text '{text}' on screen")
            return False

    elif act_type == "done":
        print("✅ Goal Achieved.")
        return True
    
    return False

def _find_text_on_screen(target_text: str) -> Optional[Tuple[int, int]]:
    """Finds approximate coordinates of text using VLM."""
    if not VISION_ENABLED:
        return None
        
    try:
        screenshot_b64, _ = capture_screenshot()
        width, height = get_screen_size()
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {'role': 'user', 'content': [
                    {'type': 'text', 'text': f'''Find the text "{target_text}" in this screenshot.
Screen size: {width}x{height} pixels.
Return ONLY the center coordinates as: x,y
If not found, return: NOT_FOUND'''},
                    {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{screenshot_b64}'}}
                ]}
            ],
            temperature=0.1,
        )
        
        result = response.choices[0].message.content.strip()
        if "NOT_FOUND" in result.upper(): return None
        
        if "," in result:
            # simple parsing
            parts = result.replace(" ", "").split(",")
            # extract digits
            x = int(''.join(filter(str.isdigit, parts[0])))
            y = int(''.join(filter(str.isdigit, parts[1])))
            return (x, y)
    except Exception as e:
        print(f"OCR Error: {e}")
    return None

def get_llm_decision_with_retry(goal: str, screen_context: str, screenshot_b64: str, history: List[str] = []) -> Dict[str, Any]:
    """Sends screen info to LLM with retry logic and fallback."""
    global client, MODEL, VISION_ENABLED
    
    for attempt in range(MAX_API_RETRIES):
        if _shutdown_requested:
            return {"action": "done", "reason": "Shutdown requested"}
        
        try:
            decision = _get_llm_decision(goal, screen_context, screenshot_b64, history)
            time.sleep(API_COOLDOWN_SECONDS)  # Rate limiting
            return decision
        except Exception as e:
            print(f"⚠️ API Error (attempt {attempt + 1}/{MAX_API_RETRIES}): {e}")
            
            # Try fallback on last retry
            if attempt == MAX_API_RETRIES - 1 and AI_PROVIDER == "openrouter":
                print("🔄 Switching to fallback model (LangDB)...")
                try:
                    client, MODEL, VISION_ENABLED = get_client_and_model("langdb")
                    return _get_llm_decision(goal, screen_context, "", history)
                except Exception as fallback_error:
                    print(f"❌ Fallback also failed: {fallback_error}")
            
            time.sleep(2)  # Wait before retry
    
    return {"action": "wait", "reason": "API error after all retries"}

def _get_llm_decision(goal: str, screen_context: str, screenshot_b64: str, history: List[str] = []) -> Dict[str, Any]:
    """Internal function to get LLM decision."""
    width, height = get_screen_size()
    
    system_prompt = f"""You are an Android UI automation agent. Your job is to achieve the user's goal by navigating the mobile UI.

DEVICE INFO:
- Screen size: {width}x{height} pixels
- Coordinates are absolute pixels from top-left (0,0)

CRITICAL RULES:
1. CHECK COMPLETION FIRST: If goal is achieved, output "done"
2. AVOID LOOPS: If an action failed, try something different
3. USE COORDINATES: Click on specific pixel coordinates you see in the image
4. USE TEXT: If you see a label but are unsure of coordinates, use "click_text"
5. SWITCHING APPS: Go HOME first, then find the app
6. SCROLLING: If element not visible, scroll to find it
7. AFTER TYPING: Press ENTER to submit

Output ONLY valid JSON:
{{"action": "click", "coordinate": [x, y], "reason": "why"}}
{{"action": "click_text", "text": "Label Name", "reason": "safer than coords"}}
{{"action": "type", "text": "hello", "reason": "why"}}
{{"action": "enter", "reason": "submit"}}
{{"action": "scroll", "direction": "down", "reason": "why"}}
{{"action": "home", "reason": "go home"}}
{{"action": "back", "reason": "go back"}}
{{"action": "done", "reason": "goal achieved"}}"""
    
    history_str = "\n".join([f"- {h}" for h in history[-5:]])
    
    if VISION_ENABLED and screenshot_b64:
        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"GOAL: {goal}\n\nHISTORY:\n{history_str}\n\nLook at the screenshot and decide what action to take."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{screenshot_b64}"}}
                ]
            }
        ]
    else:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"GOAL: {goal}\n\nHISTORY:\n{history_str}\n\nUI_ELEMENTS:\n{screen_context}"}
        ]
    
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.7,
    )
    
    content = response.choices[0].message.content
    
    # Parse JSON from response
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0]
    elif "```" in content:
        content = content.split("```")[1].split("```")[0]
    
    return json.loads(content.strip())

def run_agent(goal: str, max_steps=10):
    """Main agent loop with all guardrails."""
    global _shutdown_requested
    
    mode = "Vision" if VISION_ENABLED else "Text"
    print(f"🚀 Android Use Agent Started. Goal: {goal}")
    print(f"🤖 Model: {MODEL} ({mode} Mode)")
    
    width, height = get_screen_size()
    print(f"📱 Screen: {width}x{height}")
    
    history = []
    last_screen_hash = ""
    stuck_count = 0
    consecutive_errors = 0
    
    for step in range(max_steps):
        if _shutdown_requested:
            print("⚠️ Shutdown requested, stopping agent.")
            return
        
        print(f"\n--- Step {step + 1}/{max_steps} ---")
        broadcast_update(status=f"Step {step + 1}: Scanning Screen...", log=f"Step {step + 1}/{max_steps}: Analysis started")
        
        # 1. Perception
        print("👀 Scanning Screen...")
        screen_context = get_screen_state()
        screenshot_b64, screen_hash = capture_screenshot()
        
        # Broadcast screenshot immediately
        broadcast_update(screenshot_b64=screenshot_b64, log="👀 Scanned screen")
        
        # Stuck detection with max limit
        if screen_hash == last_screen_hash:
            stuck_count += 1
            if stuck_count >= MAX_STUCK_COUNT:
                msg = f"⚠️ Screen unchanged {stuck_count}x - max stuck limit reached, aborting"
                print(msg)
                broadcast_update(status="Error: Stuck", log=msg)
                print("💡 Tip: The device may be unresponsive or the goal is unachievable")
                return
            elif stuck_count >= 2:
                msg = "⚠️ Screen unchanged - trying recovery..."
                print(msg)
                broadcast_update(log=msg)
                run_adb_command(["shell", "input", "keyevent", "4"])
                time.sleep(2)
                continue
        else:
            stuck_count = 0
            last_screen_hash = screen_hash
        
        try:
            elements = json.loads(screen_context)
            if len(elements) == 1 and elements[0].get('type') == 'Error':
                print(f"⚠️ Warning: {elements[0].get('text')}")
            else:
                print(f"✅ Found {len(elements)} interactive elements")
        except:
            pass
        
        # 2. Reasoning with retry
        print("🧠 Thinking...")
        broadcast_update(status="Thinking...", log="🧠 analyzing screen and context...")
        decision = get_llm_decision_with_retry(goal, screen_context, screenshot_b64, history)
        
        if decision.get("action") == "wait" and "error" in decision.get("reason", "").lower():
            consecutive_errors += 1
            if consecutive_errors >= 3:
                msg = "❌ Too many consecutive API errors, aborting"
                print(msg)
                broadcast_update(status="Error: API Limit", log=msg)
                return
        else:
            consecutive_errors = 0
        
        reason = decision.get('reason', 'No reason')
        print(f"💡 Decision: {reason}")
        
        # Record history
        action_type = decision.get('action', 'unknown')
        coords = decision.get('coordinate') or decision.get('coordinates')
        
        log_entry = f"Step {step+1}: {action_type} {coords or ''} - {reason}"
        history.append(log_entry)
        
        # Broadcast decision
        broadcast_update(status=f"Action: {action_type}", log=f"💡 Decision: {reason}", action=f"{action_type} {coords or ''}")
        
        # 3. Action
        done = execute_action(decision)
        if done:
            broadcast_update(status="Goal Achieved", log="✅ Goal Achieved!")
            return
        
        time.sleep(3)
    
    msg = f"\n⚠️ Reached max steps ({max_steps}). Goal may not be fully achieved."
    print(msg)
    broadcast_update(status="Timeout", log=msg)

if __name__ == "__main__":
    GOAL = input("Enter your goal: ")
    run_agent(GOAL)