#!/bin/bash
# Development startup script

set -e

echo "Starting LLM Gateway Manager in development mode..."

# Start Docker services
docker-compose -f config/docker-compose.yml up -d

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 5

# Show logs
docker-compose -f config/docker-compose.yml logs -f
