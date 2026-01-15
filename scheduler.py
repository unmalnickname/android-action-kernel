#!/usr/bin/env python3
"""
Task Scheduler - Autonomous Background Daemon
Runs scheduled tasks automatically without user intervention
"""

import json
import time
import os
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re

TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")

class Task:
    def __init__(self, task_id: int, goal: str, schedule: str, enabled: bool = True):
        self.id = task_id
        self.goal = goal
        self.schedule = schedule  # Cron-like or "every Xm/h"
        self.enabled = enabled
        self.last_run = None
        self.next_run = None
        self._calculate_next_run()
    
    def _calculate_next_run(self):
        """Calculate next run time based on schedule"""
        now = datetime.now()
        
        # Simple interval format: "every 30m", "every 2h", "every 1d"
        match = re.match(r'every\s+(\d+)([mhd])', self.schedule.lower())
        if match:
            value = int(match.group(1))
            unit = match.group(2)
            
            if unit == 'm':
                delta = timedelta(minutes=value)
            elif unit == 'h':
                delta = timedelta(hours=value)
            elif unit == 'd':
                delta = timedelta(days=value)
            
            if self.last_run:
                self.next_run = self.last_run + delta
            else:
                self.next_run = now + delta
            return
        
        # Time-of-day format: "at 9:00", "at 14:30"
        match = re.match(r'at\s+(\d{1,2}):(\d{2})', self.schedule.lower())
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2))
            
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            self.next_run = target
            return
        
        # Default: run in 1 hour
        self.next_run = now + timedelta(hours=1)
    
    def is_due(self) -> bool:
        """Check if task should run now"""
        if not self.enabled or not self.next_run:
            return False
        return datetime.now() >= self.next_run
    
    def mark_complete(self):
        """Mark task as completed and recalculate next run"""
        self.last_run = datetime.now()
        self._calculate_next_run()
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "goal": self.goal,
            "schedule": self.schedule,
            "enabled": self.enabled,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "next_run": self.next_run.isoformat() if self.next_run else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        task = cls(data["id"], data["goal"], data["schedule"], data.get("enabled", True))
        if data.get("last_run"):
            task.last_run = datetime.fromisoformat(data["last_run"])
        if data.get("next_run"):
            task.next_run = datetime.fromisoformat(data["next_run"])
        return task

class Scheduler:
    def __init__(self):
        self.tasks: List[Task] = []
        self.running = False
        self._load_tasks()
    
    def _load_tasks(self):
        """Load tasks from JSON file"""
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, 'r') as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(t) for t in data]
            except:
                self.tasks = []
    
    def _save_tasks(self):
        """Save tasks to JSON file"""
        with open(TASKS_FILE, 'w') as f:
            json.dump([t.to_dict() for t in self.tasks], f, indent=2)
    
    def add_task(self, goal: str, schedule: str) -> Task:
        """Add a new scheduled task"""
        task_id = max([t.id for t in self.tasks], default=0) + 1
        task = Task(task_id, goal, schedule)
        self.tasks.append(task)
        self._save_tasks()
        return task
    
    def remove_task(self, task_id: int) -> bool:
        """Remove a task by ID"""
        before = len(self.tasks)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        if len(self.tasks) < before:
            self._save_tasks()
            return True
        return False
    
    def get_next_task(self) -> Optional[Task]:
        """Get the next task due to run"""
        enabled_tasks = [t for t in self.tasks if t.enabled and t.next_run]
        if not enabled_tasks:
            return None
        return min(enabled_tasks, key=lambda t: t.next_run)
    
    def get_due_tasks(self) -> List[Task]:
        """Get all tasks that are due now"""
        return [t for t in self.tasks if t.is_due()]
    
    def list_tasks(self) -> List[Dict]:
        """List all tasks with their status"""
        return [t.to_dict() for t in self.tasks]
    
    def run_daemon(self, execute_callback=None):
        """
        Main daemon loop - runs forever checking for due tasks
        execute_callback: function(goal) to execute the task
        """
        self.running = True
        print("🤖 Scheduler Daemon Started")
        print("=" * 40)
        
        while self.running:
            due_tasks = self.get_due_tasks()
            
            for task in due_tasks:
                print(f"\n⏰ Task Due: {task.goal}")
                
                if execute_callback:
                    try:
                        execute_callback(task.goal)
                        print(f"✅ Completed: {task.goal}")
                    except Exception as e:
                        print(f"❌ Failed: {e}")
                
                task.mark_complete()
                self._save_tasks()
            
            # Show next task
            next_task = self.get_next_task()
            if next_task:
                time_until = next_task.next_run - datetime.now()
                mins = int(time_until.total_seconds() / 60)
                if mins > 0:
                    print(f"\r⏳ Next: '{next_task.goal}' in {mins}m", end="", flush=True)
            
            time.sleep(30)  # Check every 30 seconds
    
    def stop(self):
        """Stop the daemon"""
        self.running = False

# CLI Interface
if __name__ == "__main__":
    import sys
    
    scheduler = Scheduler()
    
    if len(sys.argv) < 2:
        print("🗓️  Task Scheduler")
        print("-" * 40)
        print("Usage:")
        print("  python3 scheduler.py list              - List all tasks")
        print("  python3 scheduler.py add 'goal' 'schedule'")
        print("  python3 scheduler.py remove <id>")
        print("  python3 scheduler.py run               - Start daemon")
        print("")
        print("Schedule formats:")
        print("  'every 30m'  - Every 30 minutes")
        print("  'every 2h'   - Every 2 hours")
        print("  'at 9:00'    - Daily at 9:00 AM")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "list":
        tasks = scheduler.list_tasks()
        if not tasks:
            print("📭 No scheduled tasks")
        else:
            print("📋 Scheduled Tasks:")
            for t in tasks:
                status = "✅" if t["enabled"] else "⏸️"
                next_run = t["next_run"][:16] if t["next_run"] else "?"
                print(f"  {status} [{t['id']}] {t['goal']} ({t['schedule']}) → {next_run}")
    
    elif cmd == "add" and len(sys.argv) >= 4:
        goal = sys.argv[2]
        schedule = sys.argv[3]
        task = scheduler.add_task(goal, schedule)
        print(f"✅ Added task #{task.id}: '{goal}' scheduled '{schedule}'")
    
    elif cmd == "remove" and len(sys.argv) >= 3:
        task_id = int(sys.argv[2])
        if scheduler.remove_task(task_id):
            print(f"🗑️ Removed task #{task_id}")
        else:
            print(f"❌ Task #{task_id} not found")
    
    elif cmd == "run":
        def execute_task(goal):
            # Import kernel and run
            from kernel import run_agent
            run_agent(goal, max_steps=10)
        
        try:
            scheduler.run_daemon(execute_callback=execute_task)
        except KeyboardInterrupt:
            print("\n👋 Scheduler stopped")
