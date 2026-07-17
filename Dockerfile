# Use lightweight Python base image
FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set workspace directory inside container
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code files
COPY . .

# Set dynamic port environmental variable (Render, Railway, GCP compatibility)
ENV PORT=8080
EXPOSE 8080

# Run using production gunicorn WSGI server
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:$PORT --workers 4 --threads 2 app:app"]
