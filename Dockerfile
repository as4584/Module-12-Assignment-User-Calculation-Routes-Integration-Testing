# FastAPI User Management API - Production Dockerfile
#
# This Dockerfile creates a lightweight, secure production image
# for the FastAPI application with user management.
#
# Build: docker build -t fastapi-user-management .
# Run: docker run -p 8000:8000 -e DATABASE_URL=<your-db-url> fastapi-user-management

# Use official Python slim image for smaller size
FROM python:3.11-slim

# Set environment variables
# Prevents Python from writing pyc files to disc
ENV PYTHONDONTWRITEBYTECODE=1
# Prevents Python from buffering stdout and stderr
ENV PYTHONUNBUFFERED=1
# Set the working directory
WORKDIR /app

# Install system dependencies required for psycopg2 and bcrypt
# These are needed for compiling the Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user for security
# Running as non-root prevents container escape attacks
RUN addgroup --system --gid 1001 appgroup && \
    adduser --system --uid 1001 --gid 1001 appuser

# Copy only requirements first to leverage Docker cache
# This way, dependencies are only reinstalled when requirements change
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Change ownership to non-root user
RUN chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Expose the port the app runs on
EXPOSE 8000

# Health check to verify the container is running correctly
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')" || exit 1

# Run the application with uvicorn
# --host 0.0.0.0 allows external connections
# --port 8000 matches the exposed port
# --workers 1 for development (increase for production)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
