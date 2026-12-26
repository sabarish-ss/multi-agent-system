# Multi-Agent System Design (Google ADK & MCP)

A structured collection of **19 runnable agent implementations** and **13 architecture notes** built with **Google's Agent Development Kit (ADK)** and **Model Context Protocol (MCP)** — progressing from single-tool agents to custom shell MCP servers with approval prompts, persistent SQLite sessions/memory, authorization callbacks, and SSE streaming.

> **Quickstart:** See [`codebase/README.md`](./codebase/README.md) for Python 3.11+ & Node.js 18+ setup instructions.

---

## Architecture Progression

```text
01 Tools & Search  ──►  02 Structured Output  ──►  03 MCP & Approvals
        │                                                 │
        ▼                                                 ▼
04 Sessions & Memory  ◄──  05 Guardrail Callbacks  ◄──  06 SSE Streaming
```

---

## Runnable Agent Implementations (`codebase/`)

| Category | Agent Folder | What It Demonstrates |
| :--- | :--- | :--- |
| **Tools** | [`google_agent`](./codebase/google_agent) | Built-in `google_search` web search tool |
| **Tools** | [`code_execution_agent`](./codebase/code_execution_agent) | Writing and executing Python via `BuiltInCodeExecutor` |
| **Tools** | [`world_clock_agent`](./codebase/world_clock_agent) | Custom function tool (`get_current_time`) across time zones |
| **Tools** | [`tavily_search_agent`](./codebase/tavily_search_agent) | Integrating LangChain tools (`LangchainTool`) inside ADK |
| **Tools** | [`combined_tool_agent`](./codebase/combined_tool_agent) | Combining function tools, Search, Code Execution & Tavily |
| **Tools** | [`course_refund_agent`](./codebase/course_refund_agent) | Stateful refund assistant reading/writing SQLite |
| **Structured Output** | [`structured_output_agent`](./codebase/structured_output_agent) | Pydantic schema extraction from enquiry messages |
| **Structured Output** | [`ticket_classifier_agent`](./codebase/ticket_classifier_agent) | Triage classifier (category, urgency, human-escalation flag) |
| **MCP** | [`mcp_agent`](./codebase/mcp_agent) | Local `stdio` filesystem MCP + remote HTTP GitHub MCP via `McpToolset` |
| **MCP** | [`coding_agent`](./codebase/coding_agent) | Three MCP servers incl. custom shell server with risky-tool approval prompts |
| **Sessions & Memory** | [`session_runner_demo`](./codebase/session_runner_demo) | Scripted `Runner` with `InMemorySessionService` |
| **Sessions & Memory** | [`runner_chatbot_demo`](./codebase/runner_chatbot_demo) | Multi-chat Streamlit UI backed by `DatabaseSessionService` (SQLite) |
| **Sessions & Memory** | [`state_demo`](./codebase/state_demo) | Passing `state_delta` and reading session state inside tools |
| **Sessions & Memory** | [`cafe_agent`](./codebase/cafe_agent) | State scopes: `user:` vs `app:` vs plain session state |
| **Sessions & Memory** | [`memory_demo`](./codebase/memory_demo) | Long-term recall via `SqliteMemoryService` / Vertex AI Memory Bank |
| **Callbacks** | [`callbacks_demo`](./codebase/callbacks_demo) | `before_tool_callback` / `after_tool_callback` interception & overrides |
| **Callbacks** | [`course_callbacks_bot`](./codebase/course_callbacks_bot) | Auth, caching, personalization, rate limiting & guardrails via callbacks |
| **Streaming** | [`streaming_demo`](./codebase/streaming_demo) | Token-by-token `StreamingMode.SSE` + streaming tool progress updates |

---

## Companion Design Notes

| Note | Topic |
| :--- | :--- |
| [`01-Google-ADK-And-Multi-Agent-Foundations.md`](./01-Google-ADK-And-Multi-Agent-Foundations.md) | ADK & multi-agent foundations |
| [`02-First-Agent-Setup-LiteLLM-And-Web-UI.md`](./02-First-Agent-Setup-LiteLLM-And-Web-UI.md) | Setup, LiteLLM & web UI |
| [`03-Tools-Function-Calling-Built-In-And-Mini-Project.md`](./03-Tools-Function-Calling-Built-In-And-Mini-Project.md) | Tools & function calling |
| [`04-Google-ADK-Plus-MCP.md`](./04-Google-ADK-Plus-MCP.md) | Connecting ADK agents to MCP servers |
| [`05-Structured-Output-And-Pydantic.md`](./05-Structured-Output-And-Pydantic.md) | Structured output & Pydantic contracts |
| [`06-ADK-Internals-Sessions-Runners-And-Events.md`](./06-ADK-Internals-Sessions-Runners-And-Events.md) | Sessions, runners & events |
| [`07-State-Management-And-State-Scopes.md`](./07-State-Management-And-State-Scopes.md) | State management & scopes |

---

<sub>Part of <a href="https://github.com/sabarish-ss">Sabarish S's AI Engineering Vault</a>.</sub>
