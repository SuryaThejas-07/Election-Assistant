FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install build deps, then remove them to keep image small
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
 && rm -rf /var/lib/apt/lists/*

# Copy only requirements first for better layer caching
COPY requirements.txt ./requirements.txt
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy application code (build context is backend/ so files land at /app)
COPY . .

WORKDIR /app
EXPOSE 8000

# Default command; Cloud Run will respect the port
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
