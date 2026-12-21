# AGENTFORGE Dockerfile
# Multi-stage build for production deployment
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY agentforge/backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY agentforge/backend/ ./backend/
COPY agentforge/frontend/ ./frontend/

# Set working directory to backend
WORKDIR /app/backend

# Expose port
EXPOSE 5000

# Environment variables
ENV FLASK_ENV=production
ENV PORT=5000
ENV DATABASE_PATH=data/agentforge.db

# Start the application
CMD ["python", "app.py"]

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/api/health || exit 1