FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency definitions first
COPY pyproject.toml uv.lock ./

# Install production dependencies without installing the project itself
RUN uv sync --locked --no-dev --no-install-project

# Copy application code
COPY . .

RUN DJANGO__SECRET_KEY="build-only-not-a-secret" \
    DB__NAME="build" \
    DB__USER="build" \
    DB__PASSWORD="build" \
    DB__HOST="localhost" \
    python manage.py collectstatic --noinput

RUN groupadd --system appuser && useradd --system --gid appuser appuser
USER appuser

EXPOSE 8000

CMD ["gunicorn", "mysite.wsgi:application", "--bind", "0.0.0.0:8000"]00"]