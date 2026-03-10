#!/bin/bash
# Setup script for LLM Gateway Manager

set -e

echo "Setting up LLM Gateway Manager..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p logs
mkdir -p litellm

# Setup Python virtual environment
echo "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Setup frontend
echo "Setting up frontend..."
cd src/frontend
bun install
cd ../..

echo "Setup complete!"
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run 'docker-compose -f config/docker-compose.yml up -d' to start services"
echo "3. Access frontend at http://localhost:3000"
echo "4. Access backend API at http://localhost:8000"
echo "5. Access LiteLLM at http://localhost:4000"
