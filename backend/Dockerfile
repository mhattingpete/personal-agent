# Backend Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including Node.js
RUN apt-get update && apt-get install -y \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Claude Code CLI globally
RUN npm install -g @anthropic-ai/claude-code

# Install uv
RUN pip install uv

# Copy project files
COPY pyproject.toml README.md ./
COPY backend/ ./backend/

# Install dependencies using uv
RUN uv pip install --system -e .

# Create a non-root user
RUN useradd -m -u 1000 appuser && \
    mkdir -p /home/appuser/.claude /home/appuser/.personal-agent && \
    chown -R appuser:appuser /app /home/appuser

# Set PYTHONPATH to include backend directory
ENV PYTHONPATH=/app/backend

# Add npm global bin to PATH
ENV PATH="/usr/local/lib/node_modules/.bin:${PATH}"

# Switch to non-root user
USER appuser

# Set home directory for Claude config
ENV HOME=/home/appuser

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
