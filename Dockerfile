FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements_rag.txt .
RUN pip install --no-cache-dir -r requirements_rag.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/rag_db data/sessions data/mcp_memory

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "agentic_app:app", "--host", "0.0.0.0", "--port", "8000"]
