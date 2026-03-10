"""
FastAPI Backend Main Entry Point
LiteLLM Management API Backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
from datetime import datetime
from routers.models import router as models_router
from routers.logs import router as logs_router
from routers.system import router as system_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="LiteLLM Management API",
    description="Backend API for managing LiteLLM models and monitoring logs",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:3001,http://localhost:3003").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(models_router)
app.include_router(logs_router)
app.include_router(system_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "LiteLLM Management API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now(),
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "models": "/api/models",
            "logs": "/api/logs",
            "system": "/api/system"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now()
    }


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("Starting LiteLLM Management API")
    logger.info(f"CORS origins: {origins}")
    logger.info(f"LiteLLM API URL: {os.getenv('LITELLM_API_URL', 'http://0.0.0.0:4000')}")
    logger.info(f"Config path: {os.getenv('LITELLM_CONFIG_PATH', './litellm_config.yaml')}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Shutting down LiteLLM Management API")


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))

    logger.info(f"Starting server on {host}:{port}")

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
