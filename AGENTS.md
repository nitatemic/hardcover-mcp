# AGENTS.md

This file provides guidance to the AI agent when working with code in this repository.

## Commands

```bash
uv sync --extra dev          # install all deps including dev
uv run pytest                # run unit tests (80 tests, E2E skipped)
uv run pytest -m e2e         # run E2E tests (requires HARDCOVER_API_KEY in .env)
uv run ruff check .          # lint
uv run ruff format .         # format
uv run ruff check --fix .    # auto-fix lint issues
docker build -t hardcover-mcp .   # build Docker image
```

## Architecture

MCP server wrapping the Hardcover GraphQL API (`https://api.hardcover.app/v1/graphql`). Three source files:

- `hardcover/client.py` — synchronous `HardcoverClient` with rate-limit handling, error hierarchy (`HardcoverError` → `AuthError`, `ForbiddenError`, `RateLimitError`, `QueryTimeoutError`, `GraphQLError`), and retry with exponential backoff on 503.
- `hardcover/queries.py` — GraphQL query strings as module-level constants. Each query is a single top-level field (API enforces max 5 per request).
- `hardcover/server.py` — MCP server: `TOOLS` list of `mcp_types.Tool` definitions, pure `_dispatch()` function mapping tool name + args to GraphQL execution, tool filtering via env vars.

**Dual type system**: `mcp_types` (Tool, TextContent Pydantic models) is used for tool definitions; `mcp.types` is the MCP SDK's own models. The `handle_list_tools` and `handle_call_tool` handlers convert between them. Do not mix them.

**Environment variables**:
- `HARDCOVER_API_KEY` — required, Bearer token for the Hardcover API
- `HARDCOVER_ENABLED_TOOLS` — comma-separated allowlist; if set, only these tools are registered
- `HARDCOVER_DISABLED_TOOLS` — comma-separated denylist; ignored if allowlist is set

## Code style

- Double quotes, PEP 604 union syntax (`str | None`, not `Optional[str]`)
- `from __future__ import annotations` at top of every module
- NumPy-style docstrings with `Parameters` / `Raises` sections
- `# ----...----` section dividers within files
- Match/case for dispatch, walrus operator for inline error checks
- All tool output serialized with `json.dumps(indent=2, default=str)`

## Git conventions

Scoped branches: `fix/*`, `feat/*`. Descriptive commit messages.
