# 03 — Google ADK Tools: Function Calling, Built-In Tools & Mini Project

> **Source:** [Google ADK Tools Masterclass: Function Calling, Built-In Tools & Mini Project | CampusX](https://www.youtube.com/watch?v=CeeDMWuqe7s) (1:06:43)
> **Scope:** Custom Python function tools, docstring/type-hint contracts, built-in tools (`google_search`, `BuiltInCodeExecutor`), wrapping LangChain tools (`LangchainTool`), and the CampusX Refund Agent mini-project.

---

## 1. How Function Calling Works in ADK

ADK inspects your Python function's **signature, type hints, and docstring** to auto-generate the JSON schema for the LLM.

**Rules for writing clean ADK tools:**
1. **Type-hint all parameters and return types** (e.g. `timezone: str -> dict`).
2. **Write clear docstrings** (`Args:`, `Returns:`) — the LLM reads them to decide *when* and *how* to call the tool.
3. **Return structured `dict`s** with `"status": "success" | "error"` so the LLM can gracefully recover from errors.

### Example: `world_clock_agent/agent.py`

```python
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from google.adk.agents.llm_agent import Agent

def get_current_time(timezone: str) -> dict:
    """Get the current date and time in a given time zone.

    Args:
        timezone: An IANA time zone name, e.g. "Asia/Kolkata", "America/New_York".

    Returns:
        A dict with "status" ("success" or "error"), plus date/time or error_message.
    """
    try:
        now = datetime.now(ZoneInfo(timezone))
    except ZoneInfoNotFoundError:
        return {
            "status": "error",
            "error_message": f"Unknown time zone '{timezone}'. Use an IANA name like 'Asia/Kolkata'.",
        }
    return {
        "status": "success",
        "timezone": timezone,
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M"),
        "weekday": now.strftime("%A"),
    }

root_agent = Agent(
    model="gemini-3.5-flash",
    name="clock_agent",
    description="Tells the current time and date anywhere in the world.",
    instruction="Translate place names into IANA time zones and call get_current_time.",
    tools=[get_current_time],
)
```

---

## 2. Built-In Tools & Third-Party Wrappers

### A. `BuiltInCodeExecutor` (Sandboxed Python Execution)
```python
from google.adk.agents.llm_agent import Agent
from google.adk.code_executors import BuiltInCodeExecutor

root_agent = Agent(
    model="gemini-3.5-flash",
    name="root_agent",
    description="A helpful assistant that can write and run Python code.",
    instruction="When a question involves calculations or data analysis, write Python and execute it.",
    code_executor=BuiltInCodeExecutor(),
)
```

### B. Wrapping LangChain Tools (`LangchainTool`)
Reuse any LangChain tool (e.g., `TavilySearch`) directly inside ADK:
```python
# pip install -U langchain-tavily
from google.adk.agents.llm_agent import Agent
from google.adk.tools.langchain_tool import LangchainTool
from langchain_tavily import TavilySearch

tavily_tool = LangchainTool(tool=TavilySearch(max_results=5, topic="general"))

root_agent = Agent(
    model="gemini-3.5-flash",
    name="root_agent",
    description="A helpful assistant that can search the web.",
    instruction="Use the Tavily search tool when you need current information.",
    tools=[tavily_tool],
)
```

---

## 3. Mini Project: CampusX Refund Agent (`campusx_refund_agent`)

A production-style SQLite-backed agent demonstrating **multi-step tool orchestration**, **`ToolContext`**, and **human-in-the-loop confirmation**.

### Architecture
```text
User Query
   │
   ▼
[campusx_refund_agent]
   ├── identify_student(email, tool_context)     ──▶ stores student_email in state
   ├── get_my_enrollments(tool_context)          ──▶ reads SQLite campusx.db
   ├── check_refund_eligibility(enrollment_id)   ──▶ 7-day window & <=20% completion
   ├── request_refund(enrollment_id, reason)     ──▶ confirmation + DB write
   ├── get_refund_policy()                       ──▶ static policy facts
   └── get_refund_status(enrollment_id)          ──▶ pending vs refunded
```

### Key Design Patterns
- **State Injection in Instructions:** `{student_email?}` reads optional state directly into the system prompt.
- **Guardrails in Instructions:** Explicitly forbid inventing purchase details, amounts, or overriding tool eligibility decisions.
- **Database Safety:** Uses `@contextmanager` with `PRAGMA foreign_keys = ON` and parameterized SQLite queries.
