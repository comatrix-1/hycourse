# orchestrator/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install curl for health checks
RUN apt-get update && apt-get install -y curl

# Copy requirements first to leverage Docker cache
COPY orchestrator/requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy shared protocols and service code
COPY shared_protocol /app/shared_protocol
COPY orchestrator /app/orchestrator

# Set python path to recognize shared_protocol
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Use a shell script to ensure the server starts
COPY orchestrator/startup.sh /app/startup.sh
RUN chmod +x /app/startup.sh

CMD ["/app/startup.sh"]