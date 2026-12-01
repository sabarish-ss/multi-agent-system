# 01 — Google ADK & Multi-Agent System Foundations

> **Source:** [Google ADK Masterclass: The LangGraph Alternative You Need to Know | CampusX (Nitish Singh)](https://www.youtube.com/watch?v=d2VELpoPQzY) (45:59)
> **Scope:** Agent anatomy, Multi-Agent Systems (MAS), 5 core MAS patterns, why frameworks exist, framework landscape, and Google ADK v2 + ecosystem.

---

## 1. What Is an AI Agent?

> **"An agent is what you get when you let a model take actions in a loop toward a goal."**

LLMs are **text-in, text-out** (passive). An agent is **goal-driven** (active):

1. **Tools (Hands & Legs):** Web search, APIs, file I/O, code execution.
2. **Autonomy over Control Flow:** The agent decides the sequence of steps, not hardcoded `if/else` logic.
3. **Feedback Loop:** Act → Observe result → Adjust plan → Repeat until goal is met or it gives up.

```text
                ┌─────────────────────────┐
                │          GOAL           │
                └────────────┬────────────┘
                             ▼
     ┌───────────────────────────────────────────────┐
     │                  AGENT LOOP                   │
     │                                               │
     │   ┌─────────┐    Action     ┌─────────────┐   │
     │   │   LLM   │──────────────▶│    Tools    │   │
     │   │ (Brain) │◀──────────────│ (Hands/Legs)│   │
     │   └────┬────┘  Observation  └─────────────┘   │
     │        │ ▲                                    │
     │        ▼ │                                    │
     │   ┌─────────┐                                 │
     │   │ Memory  │                                 │
     │   └─────────┘                                 │
     └───────────────────────────────────────────────┘
```

### Minimal Vanilla Python Agent Loop (Conceptual)

```python
def run_agent(goal: str, llm, tools: dict, max_steps: int = 10) -> str:
    memory = [{"role": "user", "content": goal}]
    for _ in range(max_steps):
        response = llm.generate(memory, tools=list(tools.keys()))
        if response.is_final:
            return response.text
        tool_result = tools[response.tool_name](**response.tool_args)
        memory.append({"role": "tool", "content": str(tool_result)})
    return "Stopped: max_steps reached."
```

---

## 2. Multi-Agent Systems (MAS)

A **Multi-Agent System** splits a complex task across multiple specialized agents—each with its own **LLM, tools, memory, and loop**, but a **narrower role** (e.g., `Planner` → `Coder` → `Reviewer` → `Tester`).

### 4 Core Benefits

| Benefit | Why It Matters |
| :--- | :--- |
| **1. Focus** | Smaller prompt + fewer tools = higher accuracy per step. |
| **2. Context Window** | Each sub-agent uses its own context window and returns only a **summary** to the parent, preventing token bloat. |
| **3. Speed** | Independent subtasks run **in parallel** instead of sequentially. |
| **4. Unbiased Review** | A separate reviewer agent hasn't seen how the output was generated, eliminating self-bias. |

### 4 Trade-offs

| Trade-off | Reality |
| :--- | :--- |
| **1. Complexity** | Designing inter-agent architecture is harder than a single loop. |
| **2. Hidden Cost** | More agents = more LLM calls = faster token burn. |
| **3. Coordination Friction** | Agents can misunderstand handoffs, repeat work, or drop details. |
| **4. Harder Debugging** | Multiple agents reading/writing shared state makes root-cause tracing slower. |

---

## 3. Five Core Multi-Agent Patterns

### Pattern 1: Orchestrator-Worker
A lead agent decomposes a task, delegates subtasks to specialist workers in parallel, and merges their results.
*Example:* Research agent splitting a topic into 4 subtopics, or a coding agent spawning backend/frontend/DB explorers.

```text
          ┌──────────────┐
          │ Orchestrator │
          └──┬────┬────┬─┘
             ▼    ▼    ▼
           [W1] [W2] [W3]   (parallel workers)
             │    │    │
             ▼    ▼    ▼
          ┌──────────────┐
          │ Merge/Output │
          └──────────────┘
```

### Pattern 2: Sequential Pipeline
Agents execute strictly in order; each stage's output feeds the next.
*Example:* `Researcher` → `Writer` → `Editor` → Final Blog.

```text
[Researcher] ──▶ [Writer] ──▶ [Editor] ──▶ Final Output
```

### Pattern 3: Parallel Execution & Voting
Multiple agents evaluate the same input independently in parallel; results are aggregated (e.g., voting or scoring).
*Example:* Grading subjective answers (`Marks Grader` + `Plagiarism Checker` + `Safety/Profanity Checker`).

### Pattern 4: Proposer-Critic (Debate Loop)
A `Proposer` generates a solution; a `Critic` reviews and requests fixes in a loop until satisfied.
*Example:* `Coder` ↔ `Code Reviewer` until approval.

```text
[Proposer / Coder] ──(draft)──▶ [Critic / Reviewer]
        ▲                               │
        └─────────(feedback)────────────┘ (repeat until approved)
```

### Pattern 5: Peer Collaboration
No central boss; agents freely message and coordinate with each other (mostly experimental, e.g., simulated agent villages).

---

## 4. Why Use a Framework Instead of Vanilla Python?

Vanilla Python is great for **learning** and **simple** agents, but breaks down in production for 3 reasons:

1. **Control-Flow Plumbing:** Retries, timeouts, tool fallbacks, model gateways, and MCP tool wiring become tedious glue code.
2. **Multi-Agent Orchestration:** Handoffs, state passing, parallel fan-out, and result merging are error-prone to write by hand.
3. **Model Lock-In:** Writing directly against OpenAI's SDK ties you to its message format, tool-calling schema, streaming, and prompt caching. Switching to Anthropic or open-source models forces a rewrite. Frameworks make you **model-agnostic**.

---

## 5. Framework Landscape

| Framework | Strengths | Best Fit |
| :--- | :--- | :--- |
| **LangGraph** | Low-level control, checkpointing, pause/resume, human-in-the-loop, long-running agents (Python + JS). | Most mature; maximum control. |
| **Google ADK (v2)** | Multi-agent by default, high-level abstractions + v2 graph workflows, native A2A, Web UI, built-in evals. | Google ecosystem or rapid MAS. |
| **CrewAI** | Fast setup for role-based multi-agent crews. | Quick team-style workflows. |
| **Agno** | Fast, lightweight, built-in memory. | Simple/lightweight agents. |
| **Pydantic AI** | Strict type safety and input/output validation. | Type-safe structured pipelines. |
| **OpenAI Agents SDK** | Clean, simple, easy to learn. | Simple-to-medium OpenAI agents. |
| **Microsoft Agent Framework** | Evolution of AutoGen; deep Azure integration. | Enterprise Azure stacks. |
| **AWS Bedrock Agents / Claude SDK** | Native cloud/runtime integration. | AWS-locked or Claude-Code-style loops. |

---

## 6. Google ADK: Origin, Strengths & Trade-offs

- **What it is:** Open-source, **code-first** toolkit (not no-code) from Google for building, evaluating, and deploying agents.
- **Origin:** Built internally for **Agent Space** (internal research) and **Customer Engagement Suite (CES)**, then open-sourced at **Google Cloud Next (April 9, 2025)**.
- **ADK v2 (Google Cloud Next 2026):** Added **graph-based workflows** (similar to LangGraph) alongside its high-level abstractions.

### Google ADK Ecosystem
1. **Google ADK:** The agent & multi-agent development framework.
2. **A2A (Agent-to-Agent Protocol):** Standardized protocol for agents—even across different frameworks (e.g., ADK ↔ LangGraph)—to communicate.
3. **Agent Engine:** Managed runtime on **Vertex AI** for deploying agents to production (framework-agnostic: supports ADK, LangGraph, CrewAI).

### Key Strengths
- **Multi-agent by design** from day one.
- **Model-agnostic** (optimized for Gemini, but supports OpenAI, Anthropic, etc.).
- **Multi-language:** Python, Java, Go, and Kotlin/Android.
- **Native A2A support** out of the box.
- **Developer Experience:** Built-in **Web UI** for visual traces, evaluation, and deployment.
- **Structured Context:** Stores sessions, memory, tool outputs, and artifacts cleanly (not just raw chat logs).

### Trade-offs
- **Opinionated structure:** Enforces project layout and execution lifecycle.
- **Ecosystem gravity:** Optimized for Gemini and Google Cloud Platform.
