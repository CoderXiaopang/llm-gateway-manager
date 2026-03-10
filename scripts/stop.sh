#!/bin/bash

# Docker Compose Stop Script
# This script stops all services using Docker Compose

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

echo -e "${GREEN}=== Stopping Docker Compose Services ===${NC}"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running.${NC}"
    exit 1
fi

# Check if docker-compose.yml exists
if [ ! -f "$CONFIG_DIR/docker-compose.yml" ]; then
    echo -e "${RED}Error: docker-compose.yml not found in $CONFIG_DIR${NC}"
    exit 1
fi

# Navigate to config directory
cd "$CONFIG_DIR"

# Stop services
echo -e "${YELLOW}Stopping services...${NC}"
docker-compose down

echo -e "${GREEN}=== Services Stopped Successfully ===${NC}"

# Optional: Remove volumes (uncomment if needed)
# echo -e "${YELLOW}Removing volumes...${NC}"
# docker-compose down -v

# Optional: Remove images (uncomment if needed)
# echo -e "${YELLOW}Removing images...${NC}"
# docker-compose down --rmi all

echo ""
echo -e "${YELLOW}To start services again: $SCRIPT_DIR/start.sh${NC}"
echo -e "${YELLOW}To remove all data (volumes): docker-compose -f $CONFIG_DIR/docker-compose.yml down -v${NC}"
echo ""
