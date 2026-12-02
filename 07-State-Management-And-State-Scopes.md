# 07 — Google ADK State Management & State Scopes

> **Source:** [Google ADK State Management: State & State Scopes Explained | CampusX](https://www.youtube.com/watch?v=4DvpuT217GA) (1:00:23)
> **Scope:** Reading/writing `session.state` via `ToolContext`, `output_key`, `{var?}` instruction templating, and the 4 ADK State Scopes (Session, `user:`, `app:`, `temp:`).

---

## 1. How State Works in ADK

`session.state` is a mutable Python `dict` attached to a session. You can read/write it in three places:
1. **Inside Tools:** via `tool_context.state["key"] = value`
2. **Via `output_key`:** `Agent(..., output_key="final_reply")` automatically writes the agent's final response to `state["final_reply"]`
3. **Inside Instructions:** `{student_name?}` injects `state["student_name"]` if present (`?` prevents `KeyError` when unset)

### Example (`state_demo/state_agent/agent.py`)

```python
from google.adk.agents.llm_agent import Agent
from google.adk.tools import ToolContext

COURSE_FEES = {"genai": 4999, "google adk": 2999, "machine learning": 3999}

def save_course_choice(course: str, tool_context: ToolContext) -> dict:
    """Save the course the student wants to take."""
    tool_context.state["selected_course"] = course.lower()
    return {"status": "saved", "course": course}

def get_fee(tool_context: ToolContext) -> dict:
    """Get the fee of the course the student has selected."""
    course = tool_context.state.get("selected_course")
    if course is None:
        return {"status": "error", "message": "No course selected yet."}
    fee = COURSE_FEES.get(course)
    return {"status": "success", "course": course, "fee_inr": fee} if fee else {"status": "error"}

root_agent = Agent(
    model="gemini-3.5-flash",
    name="state_agent",
    description="A helpful assistant for CampusX students.",
    instruction="""You are the CampusX assistant.
The student's name is {student_name?}.
Explanation level: {mode?}
When the student chooses a course, call save_course_choice.
When the student asks about the fee, call get_fee.""",
    tools=[save_course_choice, get_fee],
    output_key="final_reply",
)
```

---

## 2. The 4 State Scopes (Key Prefixes)

| Prefix | Scope | Lifetime & Sharing | Example |
| :--- | :--- | :--- | :--- |
| *(none)* | **Session** | Only this `session_id` | `state["selected_course"]` |
| `user:` | **User** | Shared across all sessions for this `user_id` | `state["user:name"]` |
| `app:` | **Application** | Global across all users & sessions | `state["app:pricing_tier"]` |
| `temp:` | **Temporary** | Current invocation/turn only; discarded after | `state["temp:scratch_id"]` |
