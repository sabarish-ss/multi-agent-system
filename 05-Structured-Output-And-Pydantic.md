# 05 — Structured Output in Google ADK (with Pydantic)

> **Source:** [Structured Output in Google ADK (with Pydantic & Mini Project) | CampusX](https://www.youtube.com/watch?v=YbVAjwAMHfI) (35:48)
> **Scope:** Why regex and prompt-only JSON fail, enforcing schemas with Pydantic (`output_schema`), persisting structured output into state (`output_key`), and the Ticket Classifier mini-project.

---

## 1. Why Structured Output?

When an agent's output is consumed by **code** (a UI card, backend API, database write, or another agent) instead of a human, free-form LLM text breaks downstream code.
- **Regex / Pattern Matching** fails when the LLM varies phrasing (`Rs.` vs `₹`, `months` vs `weeks`).
- **Prompt-only JSON** fails when the LLM wraps JSON in markdown fences, adds polite prefixes, renames keys, or omits fields.

**ADK Solution (2 steps):**
1. Define a **Pydantic `BaseModel`** schema with `Field(description=...)`, `Literal`, `Optional` (`| None`), and numeric bounds (`gt=0, lt=500000`).
2. Pass `output_schema=YourModel` (and optionally `output_key="key_name"` to save it as a Python `dict` in session state).

---

## 2. Mini Project: Ticket Classifier (`ticket_classifier_agent/agent.py`)

Acts as the **entry-point router** for a multi-agent support system.

```python
from typing import Literal
from pydantic import BaseModel, Field
from google.adk import Agent

class Ticket(BaseModel):
    category: Literal["refund", "technical", "course_query", "payment", "other"] = Field(
        description="The main topic of the student's message"
    )
    urgency: Literal["low", "medium", "high"] = Field(
        description="high = blocked right now or upset; medium = needs help soon; low = general question"
    )
    needs_human: bool = Field(
        description="True if a human must handle this: money disputes, anger, or anything unclear"
    )

root_agent = Agent(
    name="ticket_classifier",
    model="gemini-3.5-flash",
    description="Classifies CampusX support messages into tickets.",
    instruction="""You classify support messages sent by CampusX students.
Read the message and fill in the ticket.
Be conservative: if money, anger or confusion is involved, set needs_human to true.""",
    output_schema=Ticket,
    output_key="ticket",   # Saved as state["ticket"] (Python dict)
)
```

### Schema Design Best Practices
- **Always use `Field(description=...)`** — the LLM uses descriptions as instructions.
- **Allow `None` (`str | None = None`)** for optional fields so the model doesn't hallucinate `"unknown"` or `0`.
- **Use `Literal[...]`** to standardize enum values (e.g., `"Gen AI"` instead of `"Generative AI"` / `"genai"`).
- **Note on `output_key`:** Each new turn overwrites `state["ticket"]` with the latest classification.
