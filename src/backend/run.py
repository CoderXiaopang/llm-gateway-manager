#!/usr/bin/env python3
"""
Development server startup script
Run with: python run.py
"""
import os
import sys
from pathlib import Path

# Add src/backend to Python path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import and run
import uvicorn
from main import app

if __name__ == "__main__":
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))

    print(f"Starting LiteLLM Management API on {host}:{port}")
    print(f"Docs available at: http://{host}:{port}/docs")
    print(f"LiteLLM API: {os.getenv('LITELLM_API_URL', 'http://0.0.0.0:4000')}")

    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
