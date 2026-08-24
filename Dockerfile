FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Dependency layer first so it's cached independently of source changes.
# "dev" is an optional-dependencies extra (ruff/basedpyright) — plain
# `uv sync` already excludes it, so the production image stays lean.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY iobserver/ ./iobserver/

ENV PATH="/app/.venv/bin:$PATH"
ENV HOST=0.0.0.0
ENV PORT=8791

EXPOSE 8791

CMD ["uvicorn", "iobserver.app:app", "--host", "0.0.0.0", "--port", "8791"]
