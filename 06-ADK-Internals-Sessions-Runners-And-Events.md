# 06 — Google ADK Internals: Sessions, Runners & Event-Driven Architecture

> **Source:** [Google ADK Internals: Sessions, Runners & Event-Driven Architecture | CampusX](https://www.youtube.com/watch?v=Z1F5pw2GwLA) (1:04:07)
> **Scope:** How `adk web` works under the hood—`SessionService`, `Session`, `Runner`, and the `Event` loop when running ADK programmatically in Python scripts.

---

## 1. The Core Execution Triad

When you move from `adk web` to your own Python backend/script, three components coordinate every conversation:

```text
User Message ──▶ [Runner] ──(loads/saves)──▶ [SessionService]
                    │                              │
                    ▼                              ▼
                 [Agent] ──(yields Events)──▶ [Session (events + state)]
```

1. **`SessionService`:** Stores and manages `Session` objects (e.g., `InMemorySessionService` for dev, `DatabaseSessionService` / `VertexAiSessionService` for prod).
2. **`Session`:** Represents one conversation (`id`, `app_name`, `user_id`, `events`, `state`).
3. **`Runner`:** Connects the `Agent` to the `SessionService`, executes the agent loop, and yields `Event` objects.

---

## 2. Programmatic Execution (`session_runner_demo/run_agent.py`)

```python
import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from session_agent.agent import root_agent

load_dotenv("session_agent/.env")  # Required in scripts (adk web does this automatically)

APP_NAME = "session_agent"
USER_ID = "nitish"

session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)

def create_session():
    return asyncio.run(session_service.create_session(app_name=APP_NAME, user_id=USER_ID))

def ask(session_id: str, text: str):
    message = types.Content(role="user", parts=[types.Part(text=text)])
    for event in runner.run(user_id=USER_ID, session_id=session_id, new_message=message):
        if event.is_final_response():
            print(f"Agent: {event.content.parts[0].text}\n")

# Demo: Conversation 1 remembers; Conversation 2 is isolated
chat_1 = create_session()
ask(chat_1.id, "Hi, my name is Nitish")
ask(chat_1.id, "What is my name?")  # -> Nitish

chat_2 = create_session()
ask(chat_2.id, "What is my name?")  # -> Doesn't know
```
