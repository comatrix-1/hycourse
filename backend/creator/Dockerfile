FROM python:3.11-slim

# Set the working directory to the root of the container logic
WORKDIR /app

# 1. Copy requirements first to leverage Docker Layer Caching
# Note: We copy from 'creator/' because the build context will be the project root
COPY creator/requirements.txt .

# 2. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy the Shared Protocol (Crucial: Sibling directory access)
COPY shared_protocol /app/shared_protocol

# 4. Copy the Creator Agent Code
COPY creator /app/creator

# 5. Set PYTHONPATH so imports like 'from shared_protocol...' work
ENV PYTHONPATH=/app

# 6. Expose the port (Azure Container Apps usually routes to 80 or 8080, we use 8000 internally)
EXPOSE 8000

# 7. Start the Service
# We point to creator.main:app because the folder structure inside /app is /app/creator
CMD ["uvicorn", "creator.main:app", "--host", "0.0.0.0", "--port", "8000"]