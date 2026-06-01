#!/bin/bash
set -e

echo "Starting FastAPI server..."
exec uvicorn orchestrator.main:app --host 0.0.0.0 --port 8000 --log-level debug