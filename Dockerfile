
# Use Python 3.12
FROM python:3.12-slim

# Python settings
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV HF_HOME=/models/huggingface

# Give pip more time for large package downloads
ENV PIP_DEFAULT_TIMEOUT=120
ENV PIP_RETRIES=10

# Project directory
WORKDIR /app

# Install required system library
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency list
COPY requirements.txt .

# Install project dependencies with retries
RUN python -m pip install \
    --no-cache-dir \
    --retries 10 \
    --timeout 120 \
    -r requirements.txt

# Copy project files
COPY . .

# Application ports
EXPOSE 8000
EXPOSE 8501

# Default command: FastAPI
CMD ["python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
