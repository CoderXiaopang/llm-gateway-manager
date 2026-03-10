"""
Backend Routers Module
"""
from routers.models import router as models_router
from routers.logs import router as logs_router
from routers.system import router as system_router

__all__ = ["models_router", "logs_router", "system_router"]
