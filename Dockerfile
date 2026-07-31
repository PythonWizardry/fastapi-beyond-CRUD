# --- Base image ---
FROM python:3.12-slim

# working directory inside the container
WORKDIR /app

# Install system-level C compiler needed by some Python packages 
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first � this is a Docker caching trick:
# If requirements.txt hasn't changed, Docker won't re-install packages on rebuild.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your project code into the container.
COPY . .

# Make sure the templates directory exists (it can disappear from git if it is empty).
RUN mkdir -p books/templates

# Copy startup script and make it executable.
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# This container will listen on port 8000.
EXPOSE 8000

# The entrypoint script runs first (waits for DB, runs migrations),
# then executes whatever CMD is passed from docker-compose.
ENTRYPOINT ["/entrypoint.sh"]
