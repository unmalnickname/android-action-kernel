#!/usr/bin/env python3
"""
Quick demo: See what agent can see and do
"""
from kernel import get_screen_state, run_agent
import json

print("="*60)
print("Step 1: What the agent sees RIGHT NOW")
print("="*60)

screen_data = get_screen_state()
elements = json.loads(screen_data)

print(f"\n✅ Found {len(elements)} interactive elements:")
for i, elem in enumerate(elements[:10], 1):
    clickable = "✓" if elem.get('clickable') else " "
    print(f"  [{clickable}] {i}. {elem.get('type'):15s} '{elem.get('text')}' at {elem.get('center')}")

if len(elements) > 10:
    print(f"\n  ... and {len(elements) - 10} more elements\n")

print("\n" + "="*60)
print("Step 2: Now the agent will interact with it")
print("="*60)

# Simple goal: tap whatever is clickable
run_agent("""
    Look at the current screen.
    If you see a 'Click' button or any clickable element, tap it.
    Otherwise, just report what you see.
""", max_steps=3)
