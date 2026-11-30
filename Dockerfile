FROM python:3.12-slim AS builder

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
COPY hardcover/ ./hardcover/

RUN pip install --no-cache-dir uv && \
    uv venv /app/.venv && \
    . /app/.venv/bin/activate && \
    uv sync

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY hardcover/ ./hardcover/
COPY pyproject.toml README.md ./

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["hardcover-mcp"]
