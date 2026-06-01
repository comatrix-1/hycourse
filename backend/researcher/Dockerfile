FROM python:3.11-slim

WORKDIR /app

# 1. Dependencies
COPY researcher/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Shared Protocol
COPY shared_protocol /app/shared_protocol

# 3. Researcher Code
COPY researcher /app/researcher

# 4. Environment & Run
ENV PYTHONPATH=/app
EXPOSE 8000

CMD ["uvicorn", "researcher.main:app", "--host", "0.0.0.0", "--port", "8000"]