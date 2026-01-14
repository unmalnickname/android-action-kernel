"""
Memory Module - Persistent session storage and app knowledge.
"""
import os
import json
from datetime import datetime
from typing import List, Dict, Optional, Any

# Storage paths
MEMORY_DIR = os.path.join(os.path.dirname(__file__), "memory")
SESSIONS_FILE = os.path.join(MEMORY_DIR, "sessions.json")
APP_KNOWLEDGE_FILE = os.path.join(MEMORY_DIR, "app_knowledge.json")

def _ensure_memory_dir():
    """Create memory directory if it doesn't exist."""
    if not os.path.exists(MEMORY_DIR):
        os.makedirs(MEMORY_DIR)

def _load_json(filepath: str) -> Dict:
    """Load JSON file, return empty dict if not exists."""
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def _save_json(filepath: str, data: Dict):
    """Save data to JSON file."""
    _ensure_memory_dir()
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)

# ============ SESSION MEMORY ============

def save_session(goal: str, steps: List[Dict], outcome: str, app: str = None):
    """
    Save a completed session to memory.
    
    Args:
        goal: What the user wanted to achieve
        steps: List of actions taken
        outcome: 'success', 'partial', or 'failed'
        app: Primary app used (optional)
    """
    sessions = _load_json(SESSIONS_FILE)
    
    if "sessions" not in sessions:
        sessions["sessions"] = []
    
    session = {
        "id": len(sessions["sessions"]) + 1,
        "timestamp": datetime.now().isoformat(),
        "goal": goal,
        "steps_count": len(steps),
        "steps_summary": [s.get("action", "unknown") for s in steps[:5]],  # First 5 actions
        "outcome": outcome,
        "app": app
    }
    
    sessions["sessions"].append(session)
    
    # Keep only last 100 sessions
    if len(sessions["sessions"]) > 100:
        sessions["sessions"] = sessions["sessions"][-100:]
    
    _save_json(SESSIONS_FILE, sessions)
    return session["id"]

def load_recent_sessions(n: int = 5) -> List[Dict]:
    """Load the N most recent sessions."""
    sessions = _load_json(SESSIONS_FILE)
    all_sessions = sessions.get("sessions", [])
    return all_sessions[-n:]

def search_memory(query: str) -> List[Dict]:
    """
    Search past sessions for similar goals.
    Returns sessions where the goal contains the query.
    """
    sessions = _load_json(SESSIONS_FILE)
    all_sessions = sessions.get("sessions", [])
    
    query_lower = query.lower()
    matches = []
    
    for session in all_sessions:
        goal = session.get("goal", "").lower()
        if query_lower in goal or any(word in goal for word in query_lower.split()):
            matches.append(session)
    
    return matches[-5:]  # Return last 5 matches

def get_success_rate() -> Dict[str, float]:
    """Get success rate statistics."""
    sessions = _load_json(SESSIONS_FILE)
    all_sessions = sessions.get("sessions", [])
    
    if not all_sessions:
        return {"total": 0, "success_rate": 0.0}
    
    total = len(all_sessions)
    successes = sum(1 for s in all_sessions if s.get("outcome") == "success")
    
    return {
        "total": total,
        "successes": successes,
        "success_rate": round(successes / total * 100, 1)
    }

# ============ APP KNOWLEDGE ============

def learn_app_pattern(app_name: str, action_pattern: str, description: str):
    """
    Store a learned navigation pattern for an app.
    
    Args:
        app_name: Name of the app
        action_pattern: What action sequence works
        description: What this pattern achieves
    """
    knowledge = _load_json(APP_KNOWLEDGE_FILE)
    
    if app_name not in knowledge:
        knowledge[app_name] = {"patterns": [], "tips": []}
    
    pattern = {
        "pattern": action_pattern,
        "description": description,
        "learned_at": datetime.now().isoformat()
    }
    
    knowledge[app_name]["patterns"].append(pattern)
    
    # Keep only last 10 patterns per app
    if len(knowledge[app_name]["patterns"]) > 10:
        knowledge[app_name]["patterns"] = knowledge[app_name]["patterns"][-10:]
    
    _save_json(APP_KNOWLEDGE_FILE, knowledge)

def get_app_knowledge(app_name: str) -> Dict:
    """Get all learned knowledge about an app."""
    knowledge = _load_json(APP_KNOWLEDGE_FILE)
    return knowledge.get(app_name, {"patterns": [], "tips": []})

def add_app_tip(app_name: str, tip: str):
    """Add a helpful tip about an app."""
    knowledge = _load_json(APP_KNOWLEDGE_FILE)
    
    if app_name not in knowledge:
        knowledge[app_name] = {"patterns": [], "tips": []}
    
    if tip not in knowledge[app_name]["tips"]:
        knowledge[app_name]["tips"].append(tip)
    
    _save_json(APP_KNOWLEDGE_FILE, knowledge)

def get_all_known_apps() -> List[str]:
    """Get list of all apps we have knowledge about."""
    knowledge = _load_json(APP_KNOWLEDGE_FILE)
    return list(knowledge.keys())

# ============ CONTEXT BUILDER ============

def get_memory_context() -> str:
    """
    Build a context string from memory for the LLM.
    Includes recent sessions and relevant knowledge.
    """
    recent = load_recent_sessions(3)
    stats = get_success_rate()
    
    context = f"MEMORY CONTEXT:\n"
    context += f"Session stats: {stats['total']} total, {stats['success_rate']}% success rate\n"
    
    if recent:
        context += "\nRecent sessions:\n"
        for s in recent:
            context += f"- Goal: {s['goal'][:50]}... | Outcome: {s['outcome']}\n"
    
    return context


if __name__ == "__main__":
    print("🧠 Memory Module Test")
    print("-" * 50)
    
    # Test session saving
    session_id = save_session(
        goal="Open Chrome and search for AI",
        steps=[{"action": "tap"}, {"action": "type"}, {"action": "enter"}],
        outcome="success",
        app="Chrome"
    )
    print(f"✅ Saved session #{session_id}")
    
    # Test loading
    recent = load_recent_sessions(3)
    print(f"📚 Recent sessions: {len(recent)}")
    
    # Test app knowledge
    learn_app_pattern("Chrome", "tap search -> type -> enter", "Search in Chrome")
    add_app_tip("Chrome", "Search bar is usually at the top")
    
    knowledge = get_app_knowledge("Chrome")
    print(f"🧠 Chrome knowledge: {len(knowledge['patterns'])} patterns, {len(knowledge['tips'])} tips")
    
    # Test stats
    stats = get_success_rate()
    print(f"📊 Stats: {stats}")
    
    print("-" * 50)
    print("✅ Memory module working!")
