# Android Action Kernel 🤖📱

A vision-powered AI agent that controls your Android device through natural language commands.

## Features

| Feature | Description |
|---------|-------------|
| **🖼️ Vision Mode** | Actually SEES your screen using Qwen2.5-VL AI |
| **📖 OCR** | Extracts and reads text from any screen |
| **🧠 Memory** | Remembers past sessions and learns patterns |
| **🎯 Smart Actions** | Tap, type, scroll, swipe with intelligent targeting |
| **🛡️ Guardrails** | Retry logic, coordinate validation, graceful shutdown |

## Quick Start

### 1. Prerequisites
```bash
# macOS
brew install android-platform-tools

# Verify ADB
adb devices
```

### 2. Install
```bash
cd android-action-kernel
pip install -r requirements.txt
```

### 3. Configure API Key
Get a **free** API key from [openrouter.ai](https://openrouter.ai)

```bash
# Edit config.sh
nano config.sh

# Add your key:
export OPENROUTER_API_KEY="your-key-here"
```

### 4. Run
```bash
./start_chat.sh
```

## Usage Examples

```
You: open youtube and search for AI tutorials
🧠 Thinking...
💡 Decision: click on the search icon
👉 Tapping: (1344, 200)
⌨️ Typing: AI tutorials
✅ Goal Achieved.

You: what app is open?
📍 Currently open: YouTube

You: scroll down
📜 Scrolling down
```

## Comparison vs Other Tools

| Feature | **Android Action Kernel** (This Project) | **Appium** | **AutoDroid** | **UI-TARS** |
| :--- | :--- | :--- | :--- | :--- |
| **Core Logic** | **Hybrid** (Registry + Vision Agent) | Script-based | LLM-only | End-to-End VLM |
| **Speed** | ⚡ **Instant** for known apps | Fast (Pre-scripted) | Slow (Thinking time) | Moderate |
| **App Launch** | 🚀 **Direct ADB** (Zero latency) | Scripted | Visual Search | Visual Search |
| **Reliability** | 🛡️ **High** (Fallback to text/ADB) | High (Flaky on UI change) | Low (Hallucinations) | High (SOTA) |
| **Setup** | 🛠️ **Simple** (1 script) | Complex (Server + Drivers) | Moderate | Complex (Model Weights) |
| **Hardware** | 💻 **Lightweight** (Cloud API) | Lightweight | Heavy (Local LLM) | Heavy (7B+ Model) |

**Why this project?**
Most agents try to "see" everything, which makes them slow (5-10s per step). We use a **Smart Router**:
- **Known Task?** (e.g., "Open Chrome") → **Executes instantly** via ADB (0.1s).
- **Unknown Task?** (e.g., "Reply to boss") → **Wakes up Vision Agent** (Qwen2.5-VL).

This hybrid approach gives you **Speed of scripts + Intelligence of AI**.

## Architecture

```mermaid
graph TD
    %% Nodes
    User([User])
    Chat[Chat Interface]
    Router{Smart Router}
    
    subgraph "Registry System"
        Reg[App Registry]
        Scan[Package Scanner]
    end
    
    subgraph "Vision Agent Core"
        Agent[Action Kernel]
        Mem[Memory Module]
        OCR[OCR Module]
        Val[Guardrails]
    end
    
    Cloud(Qwen2.5-VL API)
    ADB[ADB Bridge]
    Device[Android Device]

    %% Flow
    User -->|Command| Chat
    Chat -->|analyze| Router
    
    %% Smart Launch Path
    Router -->|Simple 'Open App'| Reg
    Reg -->|Lookup Package| Scan
    Scan -->|Query| Device
    Reg -->|Package Name| ADB
    
    %% Agent Path
    Router -->|Complex Task| Agent
    Agent -->|Capture| ADB
    ADB -->|Screenshot| Agent
    
    %% Processing
    Agent -->|Extract Text| OCR
    Agent -->|Recall| Mem
    Agent -->|Context + Image| Cloud
    Cloud -->|Decision| Val
    Val -->|Action| ADB
    
    %% Execution
    ADB -->|Tap/Type/Scroll| Device
    
    %% Styles
    style User fill:#f9f,stroke:#333
    style Cloud fill:#bbf,stroke:#333
    style Device fill:#bfb,stroke:#333
    style Router fill:#fdb,stroke:#333
```

### Component Breakdown


## Configuration

| Variable | Provider | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | OpenRouter | Free vision API (recommended) |
| `LANGDB_API_KEY` | LangDB | Fallback text-only mode |
| `AI_PROVIDER` | - | Set to `openrouter` or `langdb` |

## API Modules

### OCR Module (`ocr.py`)
```python
from ocr import extract_text_from_screen, find_text_location

# Read all visible text
text = extract_text_from_screen()

# Find where specific text appears
coords = find_text_location("Search")
```

### Memory Module (`memory.py`)
```python
from memory import save_session, search_memory, get_app_knowledge

# Save a completed task
save_session("open chrome", steps, "success", app="Chrome")

# Search past sessions
matches = search_memory("chrome")

# Get learned patterns for an app
knowledge = get_app_knowledge("YouTube")
```

### Kernel (`kernel.py`)
```python
from kernel import run_agent, get_current_app_vision

# Run the agent
run_agent("open settings and go to wifi")

# Detect current app via vision
app = get_current_app_vision()
```

## Guardrails

| Feature | Behavior |
|---------|----------|
| **Coordinate Validation** | Clamps to screen bounds |
| **API Retry (3x)** | Retries failed calls |
| **Fallback Model** | Switches to LangDB if OpenRouter fails |
| **Rate Limiting** | 1s cooldown between calls |
| **Stuck Detection** | Aborts after 3 unchanged screens |
| **CTRL+C Handler** | Graceful shutdown |

## Models

| Provider | Model | Mode | Cost |
|----------|-------|------|------|
| OpenRouter | `qwen/qwen-2.5-vl-7b-instruct:free` | Vision | Free |
| LangDB | `ui-tars-1.5-7b` | Text | ~$0.10/1M tokens |

## License

MIT License - See LICENSE file for details.

## Credits

Built with:
- [Qwen2.5-VL](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct) - Vision model
- [OpenRouter](https://openrouter.ai) - Free vision API
- [ADB](https://developer.android.com/tools/adb) - Android Debug Bridge
