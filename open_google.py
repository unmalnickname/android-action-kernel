#!/usr/bin/env python3
"""
Simple script to open Google app using android-action-kernel
"""

from kernel import run_agent

print("🚀 Starting agent to open Google app...")
print("=" * 60)

# Run the agent with the goal to open Google app
run_agent("Open Google app", max_steps=10)
