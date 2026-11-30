---
name: verify
description: Run linting and tests to verify changes are correct. Use after making code changes to confirm nothing is broken.
---

Run the full verification suite for this project:

```bash
uv run ruff check . && uv run ruff format --check . && uv run pytest
```

This runs:
1. `ruff check .` — lint for errors, style issues, and common bugs
2. `ruff format --check .` — verify formatting without modifying files
3. `uv run pytest` — run unit tests (80 tests, E2E skipped by default)

If any step fails, report the failures clearly and fix them. After fixing, re-run the full suite to confirm.

**Optional E2E tests** (require `HARDCOVER_API_KEY` in `.env`):
```bash
uv run pytest -m e2e
```

**Run specific tests:**
- Single file: `uv run pytest tests/test_client.py`
- Specific test: `uv run pytest -k "test_name"`
