# Multi-stage Docker build for HELP (Mutual Aid Tracking)
# Using uv for fast, reproducible Python dependency management

# Builder stage
FROM python:3.12-slim AS builder

WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock README.md ./

# Install uv and dependencies
RUN pip install uv && \
    uv pip install --system --editable .

# Runtime stage
FROM python:3.12-slim AS runtime

WORKDIR /app

# Copy built dependencies from builder
COPY --from=builder /usr/local /usr/local

# Copy application code
COPY . .

# Install package in editable mode without dependencies (already installed)
RUN uv pip install --system --no-deps -e .

# Collect static files
RUN python manage.py collectstatic --noinput

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings.production

# Expose port
EXPOSE 8000

# Run as non-root user
RUN useradd --create-home --shell /bin/bash djangouser
USER djangouser

# Command
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4", "--timeout", "120"]