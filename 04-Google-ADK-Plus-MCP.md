# 04 — Google ADK + MCP (Model Context Protocol)

> **Source:** [Google ADK + MCP: Connect Any Tool to Your AI Agents | CampusX](https://www.youtube.com/watch?v=XDFit6a2Inw) (1:00+)
> **Scope:** Connecting ADK agents to local & remote MCP servers via `McpToolset`, `StdioConnectionParams`, `StreamableHTTPConnectionParams`, tool filtering, and human-in-the-loop confirmation (`require_confirmation`).

---

## 1. Why MCP in Google ADK?

Instead of writing custom wrappers for every service (Filesystem, GitHub, Shell, Slack, DBs), **MCP** standardizes how agents discover and invoke external tools:
- **Local MCP Servers (`StdioConnectionParams`):** Spawned as a local subprocess over `stdin`/`stdout` (e.g., `npx @modelcontextprotocol/server-filesystem` or `python shell_server.py`).
- **Remote MCP Servers (`StreamableHTTPConnectionParams`):** Connected over HTTP/HTTPS (e.g., GitHub Copilot MCP, hosted enterprise tools).

```text
[ADK Agent]
   ├── McpToolset (Stdio) ──────▶ npx @modelcontextprotocol/server-filesystem
   ├── McpToolset (Stdio) ──────▶ python servers/shell_server.py
   └── McpToolset (HTTP)  ──────▶ Remote MCP Server (e.g. GitHub)
```

---

## 2. Connecting MCP Servers (`coding_agent/agent.py`)

```python
import os, sys
from pathlib import Path
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

WORKSPACE = Path("./workspace").resolve()
NPX = "npx.cmd" if os.name == "nt" else "npx"

# 1. Local Filesystem MCP Server (with tool_filter)
filesystem_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=NPX,
            args=["-y", "@modelcontextprotocol/server-filesystem", str(WORKSPACE)],
        ),
        timeout=60,
    ),
    tool_filter=[
        "list_directory", "read_text_file", "write_file", "edit_file", "search_files"
    ],
)

# 2. Custom Python MCP Server (safe-shell)
shell_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["servers/shell_server.py", "--root", str(WORKSPACE)],
        ),
        timeout=60,
    ),
    require_confirmation=lambda command=None, **_: not (
        command and command.strip().startswith(("pytest", "git status", "git diff"))
    ),
)

root_agent = Agent(
    model="gemini-3.5-flash",
    name="coding_agent",
    description="Coding assistant with filesystem and safe-shell MCP tools.",
    instruction="Use filesystem_tools for files and shell_tools for running tests/git.",
    tools=[filesystem_tools, shell_tools],
)
```

---

## 3. Building a Custom Safe-Shell MCP Server (`shell_server.py`)

Key security & code-quality patterns from `coding_agent/servers/shell_server.py`:
1. **Allowlist + Blocklist:** Only allow `{"python", "pytest", "pip", "git"}`, and block destructive subcommands (`git push`, `git reset`, `pip uninstall`).
2. **Output Truncation:** Cap tool output (`MAX_OUTPUT_CHARS = 4000`) so large logs don't blow up the LLM context window.
3. **Separation of Concerns:** Keep file reading/listing in the Filesystem MCP server, not in the shell server, so the model isn't torn between two overlapping tools.
4. **Human-in-the-Loop (`require_confirmation`):** Auto-approve safe read-only commands (`pytest`, `git status`), and prompt the user before executing anything else.
