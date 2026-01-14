#!/usr/bin/env python3
"""
Interactive Chat UI for Android Agent
Give natural language commands to control your Android device
"""

import os
import sys
from kernel import run_agent, get_screen_state
import json
from datetime import datetime
import subprocess

def print_header():
    """Print chat UI header"""
    print("\n" + "="*70)
    print("🤖 ANDROID AGENT CHAT")
    print("="*70)
    print("💬 Give me commands in natural language")
    print("📱 I'll control your Android device automatically")
    print("\nExamples:")
    print("  • 'Open Shopper app'")
    print("  • 'Go to Profile section'")
    print("  • 'Tap the Accept Batch button'")
    print("  • 'Check if there are any batches available'")
    print("\nCommands:")
    print("  /help     - Show this help")
    print("  /screen   - Show current screen elements")
    print("  /settings - Open macOS Privacy settings (for permissions)")
    print("  /quit     - Exit chat")
    print("="*70 + "\n")

def get_current_app():
    """Detect which app is currently open using robust parsing"""
    try:
        # Method 1: 'dumpsys activity top' - most reliable for top activity
        result = subprocess.run(
            ["adb", "shell", "dumpsys", "activity", "top"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        output = result.stdout
        
        # Map common packages to names
        APP_MAP = {
            "com.instacart.shopper": "Shopper",
            "com.google.android.youtube": "YouTube",
            "com.google.android.googlequicksearchbox": "Google",
            "com.android.chrome": "Chrome",
            "com.google.android.gm": "Gmail",
            "com.whatsapp": "WhatsApp",
            "com.google.android.apps.maps": "Maps",
            "com.android.settings": "Settings",
            "com.twitter.android": "X",
            "com.sec.android.app.camera": "Camera",
            "com.comet.android": "Comet",
            "host.exp.exponent": "Expo Go",
            "com.sec.android.app.launcher": "Home Screen",
            "com.google.android.apps.nexuslauncher": "Home Screen"
        }

        # Parse ACTIVITY line
        # ACTIVITY com.package.name/.ActivityName ...
        for line in output.split('\n'):
            line = line.strip()
            if line.startswith("ACTIVITY"):
                parts = line.split(' ')
                if len(parts) > 1:
                    component = parts[1] # com.package.name/.ActivityName
                    package = component.split('/')[0]
                    
                    # Check exact map
                    if package in APP_MAP:
                        return APP_MAP[package]
                    
                    # Check generic map
                    for known_pkg, name in APP_MAP.items():
                        if known_pkg in package:
                            return name
                    
                    # Return package if unknown
                    return package

        return 'Unknown App'
    except:
        return 'Unknown'

def show_screen_info():
    """Show what's currently on the screen"""
    current_app = get_current_app()
    print(f"\n📱 Current App: {current_app}")
    print("-" * 70)
    try:
        screen_json = get_screen_state()
        elements = json.loads(screen_json)
        
        if len(elements) == 1 and elements[0].get('type') == 'Error':
             print(f"❌ Perception Error: {elements[0].get('text')}")
        else:
            print(f"Found {len(elements)} interactive elements:\n")
            
            for i, elem in enumerate(elements[:15], 1):
                clickable = "✓" if elem.get('clickable') else " "
                text = elem.get('text', '')[:40]  # Truncate long text
                print(f"  [{clickable}] {elem.get('type'):15s} '{text}'")
            
            if len(elements) > 15:
                print(f"\n  ... and {len(elements) - 15} more elements")
    except Exception as e:
        print(f"❌ Error reading screen: {e}")
    print("-" * 70 + "\n")

def smart_execute(user_input):
    """
    Smart executor - uses app registry for intelligent routing.
    Simple commands → Direct launch from registry (instant)
    Complex commands → Vision agent (thorough)
    """
    import subprocess
    from app_registry import get_app_package, smart_launch_app
    
    # Detect current app context
    current_app = get_current_app()
    
    lower_input = user_input.lower()
    
    # Skip smart launch for complex/multi-step commands
    if ' and ' in lower_input or len(lower_input.split()) > 5:
        return False
    
    # Check for "open X" pattern
    if any(word in lower_input for word in ['open', 'launch', 'start']):
        # Extract app name from command
        words = lower_input.split()
        for i, word in enumerate(words):
            if word in ['open', 'launch', 'start'] and i + 1 < len(words):
                app_name = ' '.join(words[i+1:i+3])  # Take up to 2 words
                app_name = app_name.replace(' app', '').strip()
                
                # Check registry for this app
                package = get_app_package(app_name)
                if package:
                    if current_app and app_name.lower() in current_app.lower():
                        print(f"✅ Already in {current_app}")
                        return True
                    
                    print(f"🚀 Quick launching {app_name}...")
                    smart_launch_app(app_name)
                    import time
                    time.sleep(2)
                    return True
                break
    
    return False  # Let agent handle it

def chat_loop():
    """Main chat loop"""
    # Check API key based on provider
    ai_provider = os.environ.get("AI_PROVIDER", "openrouter")
    if ai_provider == "openrouter":
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key or api_key == "your-openrouter-api-key-here":
            print("\n❌ Error: OPENROUTER_API_KEY not set!")
            print("Please edit config.sh and add your OpenRouter API key.")
            print("Get a free key at: https://openrouter.ai\n")
            sys.exit(1)
    else:
        if not os.environ.get("LANGDB_API_KEY"):
            print("\n❌ Error: LANGDB_API_KEY not set!")
            print("Please edit config.sh and add your LangDB API key.\n")
            sys.exit(1)
    
    print_header()
    
    conversation_history = []
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['/quit', '/exit', 'quit', 'exit']:
                print("\n👋 Goodbye!\n")
                break
            
            elif user_input.lower() in ['/help', 'help']:
                print_header()
                continue
            
            elif user_input.lower() in ['/screen', 'screen']:
                show_screen_info()
                continue
            
            # Log command
            timestamp = datetime.now().strftime("%H:%M:%S")
            conversation_history.append({
                "time": timestamp,
                "user": user_input
            })
            
            # Try smart execution first (direct app launch)
            if smart_execute(user_input):
                print()  # Just add newline after direct launch
                continue
            
            # Execute agent command for everything else
            # Add context about current app
            current_app = get_current_app()
            context_msg = f" (Currently in: {current_app})" if current_app != 'Unknown' else ""
            print(f"\n🤖 Agent: Executing '{user_input}'{context_msg}...")
            print("-" * 70)
            
            try:
                # Provide context to agent in the goal
                contextual_goal = f"Currently in {current_app}. {user_input}"
                run_agent(contextual_goal, max_steps=15)
                print("-" * 70)
                print("✅ Command completed!\n")
                
            except KeyboardInterrupt:
                print("\n⚠️  Command interrupted by user\n")
                continue
                
            except Exception as e:
                print(f"\n❌ Error: {e}\n")
                print("Try being more specific or use /screen to see what's available\n")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        
        except EOFError:
            print("\n\n👋 Goodbye!\n")
            break

if __name__ == "__main__":
    try:
        chat_loop()
    except Exception as e:
        print(f"\n❌ Fatal error: {e}\n")
        sys.exit(1)
