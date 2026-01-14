"""
OCR Module - Extract text from Android screen using vision AI.
"""
import os
from typing import List, Dict, Optional, Tuple
from kernel import client, MODEL, VISION_ENABLED, capture_screenshot, get_screen_size

def extract_text_from_screen() -> str:
    """
    Uses vision AI to extract all visible text from the current screen.
    Returns the extracted text as a string.
    """
    if not VISION_ENABLED:
        return "(OCR requires vision mode - set AI_PROVIDER=openrouter)"
    
    try:
        screenshot_b64, _ = capture_screenshot()
        if not screenshot_b64:
            return "(No screenshot available)"
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {'role': 'user', 'content': [
                    {'type': 'text', 'text': '''Extract ALL visible text from this Android screenshot.
Format the text in reading order (top to bottom, left to right).
Include: app titles, buttons, labels, notifications, any visible text.
Just return the text, no explanations.'''},
                    {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{screenshot_b64}'}}
                ]}
            ],
            temperature=0.1,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"(OCR error: {e})"

def find_text_location(target_text: str) -> Optional[Tuple[int, int]]:
    """
    Finds the approximate screen coordinates of specific text.
    Returns (x, y) center coordinates or None if not found.
    """
    if not VISION_ENABLED:
        return None
    
    try:
        screenshot_b64, _ = capture_screenshot()
        if not screenshot_b64:
            return None
        
        width, height = get_screen_size()
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {'role': 'user', 'content': [
                    {'type': 'text', 'text': f'''Find the text "{target_text}" in this screenshot.
Screen size: {width}x{height} pixels.
Return ONLY the approximate center coordinates as: x,y
If not found, return: NOT_FOUND'''},
                    {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{screenshot_b64}'}}
                ]}
            ],
            temperature=0.1,
        )
        
        result = response.choices[0].message.content.strip()
        
        if "NOT_FOUND" in result.upper():
            return None
        
        # Parse coordinates
        if "," in result:
            parts = result.replace(" ", "").split(",")
            x = int(''.join(filter(str.isdigit, parts[0])))
            y = int(''.join(filter(str.isdigit, parts[1])))
            return (x, y)
        
        return None
    except Exception as e:
        print(f"⚠️ OCR location error: {e}")
        return None

def get_screen_summary() -> Dict[str, any]:
    """
    Gets a structured summary of the current screen.
    Returns dict with app name, main elements, and visible text.
    """
    if not VISION_ENABLED:
        return {"error": "Vision mode required"}
    
    try:
        screenshot_b64, _ = capture_screenshot()
        if not screenshot_b64:
            return {"error": "No screenshot"}
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {'role': 'user', 'content': [
                    {'type': 'text', 'text': '''Analyze this Android screenshot and provide a JSON summary:
{
  "app": "app name",
  "screen_type": "home/settings/list/form/etc",
  "main_elements": ["button1", "button2"],
  "key_text": ["important text items"],
  "possible_actions": ["what user can do here"]
}
Return ONLY valid JSON.'''},
                    {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{screenshot_b64}'}}
                ]}
            ],
            temperature=0.1,
        )
        
        import json
        content = response.choices[0].message.content.strip()
        # Handle markdown code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        return json.loads(content.strip())
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    print("📖 OCR Test - Extracting text from screen...")
    print("-" * 50)
    text = extract_text_from_screen()
    print(text)
    print("-" * 50)
    print("\n📍 Testing text location finder...")
    loc = find_text_location("Chrome")
    print(f"Chrome location: {loc}")
