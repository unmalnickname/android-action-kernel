#!/usr/bin/env python3
"""
Example: Navigate within Instacart Shopper app using AI agent
Demonstrates UI navigation, button tapping, and multi-step workflows
"""

from kernel import run_agent
import os

# Make sure Gemini API key is set
if not os.environ.get("GEMINI_API_KEY"):
    print("❌ Error: GEMINI_API_KEY not set!")
    print("Run: export GEMINI_API_KEY='your-key'")
    exit(1)

print("="*60)
print("Instacart Shopper App - AI Navigation Demo")
print("="*60)

# Example 1: Simple UI interaction
print("\n📱 Example 1: Check for batches")
run_agent("""
    I'm in the Shopper app.
    Look at the screen and tell me if there are any batches available.
    If you see a 'Click' or 'Accept' button, tap it.
""", max_steps=5)

# Example 2: Multi-step workflow
# Uncomment to try:
# print("\n📱 Example 2: Accept first batch")
# run_agent("""
#     In the Shopper app:
#     1. Look for available batches
#     2. Find the batch with the highest payment
#     3. Tap to accept it
# """, max_steps=10)

# Example 3: Form filling
# Uncomment to try:
# print("\n📱 Example 3: Update profile")
# run_agent("""
#     Go to profile settings and update my hours to 
#     Monday-Friday, 9am-5pm
# """, max_steps=15)

print("\n" + "="*60)
print("✅ Demo complete!")
print("="*60)
