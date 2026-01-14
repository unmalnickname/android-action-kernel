#!/usr/bin/env python3
"""
Quick test to verify LangDB UI-TARS API is working
"""
import os
from openai import OpenAI

# Load API key
api_key = os.environ.get("LANGDB_API_KEY")
if not api_key:
    # Try loading from config
    import subprocess
    result = subprocess.run("source config.sh && echo $LANGDB_API_KEY", shell=True, capture_output=True, text=True)
    api_key = result.stdout.strip()

if not api_key:
    print("❌ LANGDB_API_KEY not found!")
    print("Run: source config.sh")
    exit(1)

print(f"🔑 API Key: {api_key[:20]}...")
print(f"🌐 Endpoint: https://api.us-east-1.langdb.ai/v1")
print(f"🤖 Model: ui-tars-1.5-7b")
print("-" * 50)

# Create client with CORRECT endpoint
client = OpenAI(
    api_key=api_key,
    base_url="https://api.us-east-1.langdb.ai/v1"
)

# Test request
print("📡 Sending test request...")
try:
    response = client.chat.completions.create(
        model="ui-tars-1.5-7b",
        messages=[
            {"role": "system", "content": "You are a mobile UI navigation agent. Output JSON only."},
            {"role": "user", "content": "Goal: Open YouTube. Screen shows a home screen with YouTube icon at coordinates [540, 800]. What action should I take? Output as JSON."}
        ],
        temperature=0.7
    )
    
    print("✅ Response received!")
    print("-" * 50)
    print(f"Model Response:\n{response.choices[0].message.content}")
    print("-" * 50)
    print("🎉 UI-TARS is working correctly!")
    
except Exception as e:
    print(f"❌ API Error: {e}")
    print("\nPossible issues:")
    print("1. Invalid API key")
    print("2. Model not available")
    print("3. Network issue")
