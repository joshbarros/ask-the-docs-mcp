# Ask the Docs — MCP server

Expose a production RAG system as a **Model Context Protocol (MCP) server** — usable from any MCP client (Claude Desktop, Cursor, Claude Code, …).

![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![mcp](https://img.shields.io/badge/protocol-MCP-orange)

## What it is

Three tools over a small corpus of AI-engineering docs:

| Tool | What it does |
|------|--------------|
| `search_docs(query, k)` | BM25 retrieval over the corpus |
| `ask(question)` | Grounded answer with inline citations (`[rag:1]`) via OpenRouter |
| `list_sources()` | Indexed sources + chunk count |

No API key? `ask` falls back to the top retrieved chunk — the server never dead-ends.

## Use it

```bash
uv run app/server.py                      # stdio (Claude Desktop / Claude Code)
uv run mcp run app/server.py              # same, via the MCP CLI
```

**Claude Desktop** (`claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "ask-the-docs": {
      "command": "uv",
      "args": ["run", "app/server.py"]
    }
  }
}
```

**Claude Code / Cursor**: add the same command as an MCP server.

## Why this matters

MCP is how tools get exposed to agents in 2026. A recruiter sees this and knows you can
build agent integrations, not just call a chat API. It pairs with [ask-the-docs](https://github.com/joshbarros/ask-the-docs) (the RAG) and [operator](https://github.com/joshbarros/operator) (the harness).
