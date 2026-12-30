FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

WORKDIR /app

# Install dependencies first (cached as long as they don't change)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Then copy the code
COPY . .

EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]