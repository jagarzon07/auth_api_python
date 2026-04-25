# Stage 1: Build
FROM python:3.8-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Production
FROM python:3.8-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create data directory for database
RUN mkdir -p /app/data && chown -R nobody:nogroup /app/data

ENV NODE_ENV=production
ENV PORT=3000
ENV DB_PATH=/app/data/database.db

EXPOSE 3000

USER nobody

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000"]
