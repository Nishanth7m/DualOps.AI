# Multi-stage build to minimize container size
FROM python:3.12-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY dualops/backend/requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Final production stage
FROM python:3.12-slim

WORKDIR /app

# Install nmap for the Real Scan Engine
RUN apt-get update && apt-get install -y --no-install-recommends \
    nmap \
    && rm -rf /var/lib/apt/lists/*

# Copy installed python dependencies from builder stage
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Create database data directory
RUN mkdir -p /app/data

# Copy static frontend assets to the workspace root inside container (/app)
COPY *.html /app/
COPY dualops-sample-report.pdf /app/

# Copy backend application source code matching the local workspace directory structure
COPY dualops/backend/app /app/dualops/backend/app

# Set execution working directory to the backend directory
WORKDIR /app/dualops/backend

# Set environment defaults
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV DATABASE_URL=sqlite+aiosqlite:////app/data/dualops.db
ENV DEBUG=False

EXPOSE 8000

# Run uvicorn server
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
