#!/usr/bin/env python3
"""
Multi-Step Planner - Breaks complex goals into executable sub-tasks
Uses LLM to decompose high-level goals and tracks progress
"""

import json
import os
import time
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

PLANS_DIR = os.path.join(os.path.dirname(__file__), "plans")
os.makedirs(PLANS_DIR, exist_ok=True)

@dataclass
class Step:
    """A single step in a plan"""
    id: int
    description: str
    status: str = "pending"  # pending, in_progress, completed, failed
    result: str = ""
    attempts: int = 0

@dataclass
class Plan:
    """A multi-step execution plan"""
    id: str
    goal: str
    steps: List[Step]
    status: str = "pending"  # pending, in_progress, completed, failed
    created_at: str = ""
    current_step: int = 0
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

class Planner:
    def __init__(self, llm_client=None, model=None):
        self.client = llm_client
        self.model = model
    
    def create_plan(self, goal: str) -> Plan:
        """
        Use LLM to decompose a complex goal into executable steps.
        """
        print(f"🧠 Planning: {goal}")
        
        # If no LLM client, use simple heuristics
        if not self.client:
            steps = self._simple_decomposition(goal)
        else:
            steps = self._llm_decomposition(goal)
        
        plan = Plan(
            id=f"plan_{int(time.time())}",
            goal=goal,
            steps=steps
        )
        
        self._save_plan(plan)
        return plan
    
    def _simple_decomposition(self, goal: str) -> List[Step]:
        """Simple rule-based decomposition for common patterns"""
        goal_lower = goal.lower()
        steps = []
        step_id = 1
        
        # Pattern: "open X and do Y"
        if " and " in goal_lower:
            parts = goal.split(" and ")
            for part in parts:
                steps.append(Step(id=step_id, description=part.strip()))
                step_id += 1
        
        # Pattern: "search for X on Y"
        elif "search for" in goal_lower and " on " in goal_lower:
            import re
            match = re.search(r'search for (.+) on (.+)', goal_lower)
            if match:
                query, app = match.groups()
                steps = [
                    Step(id=1, description=f"Open {app}"),
                    Step(id=2, description=f"Find and tap the search bar"),
                    Step(id=3, description=f"Type '{query}'"),
                    Step(id=4, description=f"Submit the search")
                ]
        
        # Pattern: "order X from Y"
        elif "order" in goal_lower and " from " in goal_lower:
            import re
            match = re.search(r'order (.+) from (.+)', goal_lower)
            if match:
                item, app = match.groups()
                steps = [
                    Step(id=1, description=f"Open {app}"),
                    Step(id=2, description=f"Search for '{item}'"),
                    Step(id=3, description=f"Select the item"),
                    Step(id=4, description=f"Add to cart"),
                    Step(id=5, description=f"Go to checkout"),
                    Step(id=6, description=f"Confirm order")
                ]
        
        # Default: single step
        if not steps:
            steps = [Step(id=1, description=goal)]
        
        return steps
    
    def _llm_decomposition(self, goal: str) -> List[Step]:
        """Use LLM to decompose the goal"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{
                    "role": "system",
                    "content": """You are a mobile task planner. Given a goal, break it into simple, 
                    atomic steps that can be executed on an Android phone.
                    
                    Rules:
                    - Each step should be ONE action (tap, type, scroll, etc.)
                    - Be specific about what to tap/type
                    - Include app opening if needed
                    - Return as JSON array: [{"step": 1, "action": "description"}, ...]
                    """
                }, {
                    "role": "user",
                    "content": f"Break this goal into steps: {goal}"
                }],
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            # Parse JSON from response
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                steps_data = json.loads(json_match.group())
                return [
                    Step(id=s.get("step", i+1), description=s.get("action", s.get("description", "")))
                    for i, s in enumerate(steps_data)
                ]
        except Exception as e:
            print(f"⚠️ LLM decomposition failed: {e}")
        
        return self._simple_decomposition(goal)
    
    def execute_plan(self, plan: Plan, execute_callback=None) -> bool:
        """
        Execute a plan step by step.
        execute_callback: function(step_description) -> bool (success)
        """
        print(f"\n🚀 Executing Plan: {plan.goal}")
        print(f"   Steps: {len(plan.steps)}")
        print("-" * 40)
        
        plan.status = "in_progress"
        
        for i, step in enumerate(plan.steps):
            if step.status == "completed":
                continue  # Skip already completed steps
            
            plan.current_step = i
            step.status = "in_progress"
            step.attempts += 1
            
            print(f"\n📍 Step {step.id}/{len(plan.steps)}: {step.description}")
            
            if execute_callback:
                try:
                    success = execute_callback(step.description)
                    if success:
                        step.status = "completed"
                        step.result = "Success"
                        print(f"   ✅ Completed")
                    else:
                        step.status = "failed"
                        step.result = "Execution returned False"
                        print(f"   ❌ Failed")
                        
                        if step.attempts >= 2:
                            print(f"   ⚠️ Max attempts reached for step")
                            plan.status = "failed"
                            self._save_plan(plan)
                            return False
                except Exception as e:
                    step.status = "failed"
                    step.result = str(e)
                    print(f"   ❌ Error: {e}")
            else:
                # No callback, just mark as completed
                step.status = "completed"
                print(f"   ⏭️ Skipped (no executor)")
            
            self._save_plan(plan)
            time.sleep(1)  # Brief pause between steps
        
        plan.status = "completed"
        self._save_plan(plan)
        print(f"\n🎉 Plan completed!")
        return True
    
    def resume_plan(self, plan_id: str, execute_callback=None) -> bool:
        """Resume an interrupted plan"""
        plan = self._load_plan(plan_id)
        if not plan:
            print(f"❌ Plan not found: {plan_id}")
            return False
        
        print(f"🔄 Resuming plan: {plan.goal}")
        return self.execute_plan(plan, execute_callback)
    
    def list_plans(self) -> List[Dict]:
        """List all saved plans"""
        plans = []
        for filename in os.listdir(PLANS_DIR):
            if filename.endswith(".json"):
                plan = self._load_plan(filename[:-5])
                if plan:
                    plans.append({
                        "id": plan.id,
                        "goal": plan.goal,
                        "status": plan.status,
                        "steps": len(plan.steps),
                        "current": plan.current_step
                    })
        return plans
    
    def _save_plan(self, plan: Plan):
        """Save plan to disk"""
        filepath = os.path.join(PLANS_DIR, f"{plan.id}.json")
        with open(filepath, 'w') as f:
            data = {
                "id": plan.id,
                "goal": plan.goal,
                "status": plan.status,
                "created_at": plan.created_at,
                "current_step": plan.current_step,
                "steps": [asdict(s) for s in plan.steps]
            }
            json.dump(data, f, indent=2)
    
    def _load_plan(self, plan_id: str) -> Optional[Plan]:
        """Load plan from disk"""
        filepath = os.path.join(PLANS_DIR, f"{plan_id}.json")
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'r') as f:
            data = json.load(f)
            steps = [Step(**s) for s in data["steps"]]
            return Plan(
                id=data["id"],
                goal=data["goal"],
                steps=steps,
                status=data["status"],
                created_at=data["created_at"],
                current_step=data["current_step"]
            )

# CLI Interface
if __name__ == "__main__":
    import sys
    
    planner = Planner()
    
    if len(sys.argv) < 2:
        print("🧠 Multi-Step Planner")
        print("-" * 40)
        print("Usage:")
        print("  python3 planner.py plan 'complex goal'")
        print("  python3 planner.py list")
        print("  python3 planner.py run <plan_id>")
        print("")
        print("Examples:")
        print("  python3 planner.py plan 'order pizza from Uber Eats'")
        print("  python3 planner.py plan 'search for cats on YouTube'")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "plan" and len(sys.argv) >= 3:
        goal = sys.argv[2]
        plan = planner.create_plan(goal)
        print(f"\n📋 Created Plan: {plan.id}")
        print(f"   Goal: {plan.goal}")
        print(f"   Steps:")
        for step in plan.steps:
            print(f"      {step.id}. {step.description}")
    
    elif cmd == "list":
        plans = planner.list_plans()
        if not plans:
            print("📭 No saved plans")
        else:
            print("📋 Saved Plans:")
            for p in plans:
                status_icon = {"completed": "✅", "failed": "❌", "in_progress": "🔄"}.get(p["status"], "⏳")
                print(f"  {status_icon} [{p['id']}] {p['goal']} ({p['current']}/{p['steps']} steps)")
    
    elif cmd == "run" and len(sys.argv) >= 3:
        plan_id = sys.argv[2]
        
        def execute_step(description):
            from kernel import run_agent
            run_agent(description, max_steps=5)
            return True
        
        planner.resume_plan(plan_id, execute_callback=execute_step)
