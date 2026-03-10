#!/bin/bash

# Docker Compose Start Script
# This script starts all services using Docker Compose

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CONFIG_DIR="$PROJECT_ROOT/config"

echo -e "${GREEN}=== Starting Docker Compose Services ===${NC}"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Check if docker-compose.yml exists
if [ ! -f "$CONFIG_DIR/docker-compose.yml" ]; then
    echo -e "${RED}Error: docker-compose.yml not found in $CONFIG_DIR${NC}"
    exit 1
fi

# Create necessary directories
echo -e "${YELLOW}Creating necessary directories...${NC}"
mkdir -p "$CONFIG_DIR/litellm"

# Check if .env file exists, if not create from example
if [ ! -f "$CONFIG_DIR/.env" ]; then
    if [ -f "$CONFIG_DIR/.env.example" ]; then
        echo -e "${YELLOW}Creating .env file from .env.example...${NC}"
        cp "$CONFIG_DIR/.env.example" "$CONFIG_DIR/.env"
        echo -e "${YELLOW}Please update $CONFIG_DIR/.env with your API keys and configuration${NC}"
    else
        echo -e "${RED}Warning: No .env or .env.example file found${NC}"
    fi
fi

# Check if litellm_config.yaml exists
if [ ! -f "$CONFIG_DIR/litellm/litellm_config.yaml" ]; then
    echo -e "${YELLOW}Warning: litellm_config.yaml not found in $CONFIG_DIR/litellm/${NC}"
    echo -e "${YELLOW}Please create the configuration file before starting services${NC}"
fi

# Navigate to config directory
cd "$CONFIG_DIR"

# Pull latest images
echo -e "${YELLOW}Pulling latest Docker images...${NC}"
docker-compose pull

# Build custom images
echo -e "${YELLOW}Building custom Docker images...${NC}"
docker-compose build

# Start services
echo -e "${YELLOW}Starting services...${NC}"
docker-compose up -d

# Wait for services to be healthy
echo -e "${YELLOW}Waiting for services to be healthy...${NC}"
sleep 5

# Check service status
echo -e "${GREEN}Checking service status...${NC}"
docker-compose ps

# Display service URLs
echo -e "${GREEN}=== Services Started Successfully ===${NC}"
echo -e "${GREEN}LiteLLM:  http://localhost:4000${NC}"
echo -e "${GREEN}Backend:  http://localhost:8000${NC}"
echo -e "${GREEN}Frontend: http://localhost:3001${NC}"
echo ""
echo -e "${YELLOW}To view logs: docker-compose -f $CONFIG_DIR/docker-compose.yml logs -f${NC}"
echo -e "${YELLOW}To stop services: $SCRIPT_DIR/stop.sh${NC}"
echo ""

# Show logs in follow mode (optional - can be commented out)
# docker-compose logs -f
