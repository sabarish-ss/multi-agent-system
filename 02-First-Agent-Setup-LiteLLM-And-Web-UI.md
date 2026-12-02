# 02 — First Google ADK Agent: Setup, LiteLLM & Web UI

> **Source:** [Build Your First Google ADK Agent: Setup, LiteLLM Swapping & Web UI | CampusX](https://www.youtube.com/watch?v=gFA9fKOOqhc) (27:31)
> **Scope:** Project scaffolding (`adk create`), running agents (CLI, Web UI, FastAPI server), model swapping via LiteLLM, and model configuration.

---

## 1. Environment & Project Setup

```bash
# 1. Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 2. Install Google ADK (v2.x)
pip install google-adk
adk --version   # Verify v2.x
```

### Scaffold Your First Agent
```bash
adk create campusx_bot
```
The CLI prompts for:
1. **Model:** e.g. `gemini-2.5-flash` / `gemini-3.5-flash`
2. **Backend:** `Google AI` (API key from Google AI Studio), `Vertex AI`, or `Login with Google`
3. **API Key:** Saved automatically to `.env`

Generated structure:
```text
campusx_bot/
├── __init__.py   # Marks folder as a Python package (from . import agent)
├── .env          # GOOGLE_API_KEY=...
└── agent.py      # Defines root_agent
```

### Minimal `agent.py`
```python
from google.adk.agents.llm_agent import Agent

root_agent = Agent(
    model="gemini-3.5-flash",
    name="root_agent",
    description="A helpful assistant for user questions.",
    instruction="Answer user questions to the best of your knowledge.",
)
```
> **Why `description` matters:** In multi-agent systems, parent/peer agents route tasks to sub-agents by reading their `description`.

---

## 2. Three Ways to Run an ADK Agent

| Mode | Command | What It Gives You |
| :--- | :--- | :--- |
| **1. Terminal CLI** | `adk run campusx_bot` | Interactive chat directly in the terminal. |
| **2. Developer Web UI** | `adk web` | Local web UI (`http://127.0.0.1:8000`) with **multi-session chat**, **event inspector**, **token metadata**, **execution traces**, **state/artifact viewer**, and **evals**—zero custom code. |
| **3. FastAPI Server** | `adk api_server --port 8003` | Production-ready REST API with auto-generated Swagger docs at `/docs`. |

---

## 3. Model Swapping with LiteLLM

ADK is **model-agnostic** via `LiteLLM`. You can swap Gemini for OpenAI, Anthropic, or Ollama without changing agent logic.

```bash
pip install litellm
```

Add `OPENAI_API_KEY=sk-...` (or `ANTHROPIC_API_KEY`) to `.env`, then update `agent.py`:

```python
from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

root_agent = Agent(
    model=LiteLlm(model="openai/gpt-4o-mini"),
    name="root_agent",
    description="A helpful assistant.",
    instruction="Answer user questions accurately.",
)
```

---

## 4. Model Configuration (`GenerateContentConfig`)

Control determinism (`temperature`), token limits (`max_output_tokens`), and retries via `generate_content_config`:

```python
from google.adk.agents.llm_agent import Agent
from google.genai import types

root_agent = Agent(
    model="gemini-3.5-flash",
    name="root_agent",
    description="A helpful assistant.",
    instruction="Answer user questions concisely.",
    generate_content_config=types.GenerateContentConfig(
        temperature=0.3,
        max_output_tokens=800,
    ),
)
```
