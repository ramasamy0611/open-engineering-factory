# Production Dockerfile for Open Engineering Factory
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy project files
COPY pyproject.toml uv.lock ./
COPY src/ ./src/
COPY scripts/ ./scripts/

# Install dependencies
RUN uv sync --locked --no-dev

# Set the entrypoint
ENTRYPOINT ["uv", "run", "oef"]
CMD ["--help"]
