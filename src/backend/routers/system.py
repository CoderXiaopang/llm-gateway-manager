"""
System Router - System control and status endpoints
"""
from fastapi import APIRouter, HTTPException, status
import os
import logging
from datetime import datetime
from pathlib import Path
import aiosqlite

from schemas import SystemStatus, ReloadResponse, SuccessResponse
from services.config_manager import ConfigManager
from services.litellm_client import LiteLLMClient

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/system", tags=["system"])

# Initialize services
config_manager = ConfigManager()
litellm_client = LiteLLMClient()


@router.get("/status", response_model=SystemStatus)
async def get_system_status():
    """
    Get comprehensive system status

    Returns:
        System health and statistics
    """
    try:
        # Check LiteLLM health
        health = await litellm_client.health_check()

        # Get model count
        models = config_manager.get_models()
        total_models = len(models)

        # Check database
        db_path = os.getenv("LITELLM_DB_PATH", "./litellm.db")
        database_connected = False
        database_size_mb = None

        if Path(db_path).exists():
            try:
                database_connected = True
                database_size_mb = Path(db_path).stat().st_size / (1024 * 1024)
            except:
                pass

        # Build status response
        status_data = {
            "litellm_healthy": health.get("healthy", False),
            "backend_version": "1.0.0",
            "total_models": total_models,
            "database_connected": database_connected,
            "database_size_mb": database_size_mb,
            "last_reload": config_manager.get_last_modified(),
            "active_requests": 0  # Would need to track this separately
        }

        # Add LiteLLM version if available
        if health.get("data"):
            status_data["litellm_version"] = health["data"].get("version")

        return SystemStatus(**status_data)

    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get system status: {str(e)}"
        )


@router.post("/reload", response_model=ReloadResponse)
async def reload_config():
    """
    Reload LiteLLM configuration

    Returns:
        Reload operation result
    """
    try:
        result = await litellm_client.reload_config()

        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to reload configuration: {result.get('error')}"
            )

        # Get updated model count
        models = config_manager.get_models()

        return ReloadResponse(
            success=True,
            message="Configuration reloaded successfully",
            models_loaded=len(models)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reloading config: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reload configuration: {str(e)}"
        )


@router.get("/health", response_model=dict)
async def health_check():
    """
    Simple health check endpoint

    Returns:
        Health status
    """
    try:
        health = await litellm_client.health_check()

        return {
            "status": "healthy" if health.get("healthy") else "unhealthy",
            "timestamp": datetime.now(),
            "litellm": health
        }

    except Exception as e:
        logger.error(f"Error in health check: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now(),
            "error": str(e)
        }


@router.get("/config", response_model=dict)
async def get_config_info():
    """
    Get configuration file information

    Returns:
        Config file path and metadata
    """
    try:
        config_path = config_manager.get_config_path()
        last_modified = config_manager.get_last_modified()

        path_obj = Path(config_path)
        file_exists = path_obj.exists()
        file_size = None

        if file_exists:
            file_size = path_obj.stat().st_size

        return {
            "config_path": config_path,
            "exists": file_exists,
            "size_bytes": file_size,
            "last_modified": last_modified,
            "readable": os.access(config_path, os.R_OK) if file_exists else False,
            "writable": os.access(config_path, os.W_OK) if file_exists else False
        }

    except Exception as e:
        logger.error(f"Error getting config info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get config info: {str(e)}"
        )


@router.get("/database", response_model=dict)
async def get_database_info():
    """
    Get database information and statistics

    Returns:
        Database metadata and statistics
    """
    try:
        db_path = os.getenv("LITELLM_DB_PATH", "./litellm.db")
        path_obj = Path(db_path)

        if not path_obj.exists():
            return {
                "exists": False,
                "path": db_path,
                "error": "Database file not found"
            }

        # Get basic file info
        file_size = path_obj.stat().st_size
        last_modified = datetime.fromtimestamp(path_obj.stat().st_mtime)

        # Get table statistics
        conn = await aiosqlite.connect(db_path)

        # Get log count
        log_count = 0
        async with conn.execute("SELECT COUNT(*) as count FROM LiteLLM_SpendLogs") as cursor:
            row = await cursor.fetchone()
            log_count = row[0] if row else 0

        # Get oldest and newest log timestamps
        oldest_log = None
        newest_log = None

        async with conn.execute("SELECT MIN(startTime) as oldest, MAX(endTime) as newest FROM LiteLLM_SpendLogs") as cursor:
            row = await cursor.fetchone()
            if row and row[0]:
                oldest_log = datetime.fromisoformat(row[0])
                newest_log = datetime.fromisoformat(row[1])

        await conn.close()

        return {
            "exists": True,
            "path": db_path,
            "size_mb": file_size / (1024 * 1024),
            "last_modified": last_modified,
            "log_count": log_count,
            "oldest_log": oldest_log,
            "newest_log": newest_log
        }

    except Exception as e:
        logger.error(f"Error getting database info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database info: {str(e)}"
        )


@router.get("/metrics", response_model=dict)
async def get_metrics():
    """
    Get system metrics from LiteLLM

    Returns:
        Metrics data if available
    """
    try:
        metrics = await litellm_client.get_metrics()

        if not metrics.get("success"):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Metrics endpoint not available"
            )

        return metrics

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get metrics: {str(e)}"
        )


@router.post("/restart", response_model=SuccessResponse)
async def restart_litellm():
    """
    Restart LiteLLM service (requires external process manager)

    Note: This endpoint signals the need for a restart but doesn't perform it directly.
    Requires a process manager like systemd or supervisord to handle the actual restart.

    Returns:
        Success response
    """
    try:
        # In a production environment, this would signal a process manager
        # For now, we just reload the configuration
        result = await litellm_client.reload_config()

        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to trigger restart: {result.get('error')}"
            )

        return SuccessResponse(
            success=True,
            message="Restart signal sent (configuration reloaded)"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error restarting: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to restart: {str(e)}"
        )


@router.get("/settings", response_model=dict)
async def get_settings():
    """
    Get LiteLLM settings from configuration

    Returns:
        Current settings
    """
    try:
        settings = config_manager.get_settings()
        return settings

    except Exception as e:
        logger.error(f"Error getting settings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get settings: {str(e)}"
        )


@router.put("/settings", response_model=dict)
async def update_settings(
    litellm_settings: dict = None,
    general_settings: dict = None
):
    """
    Update LiteLLM settings

    Args:
        litellm_settings: LiteLLM specific settings
        general_settings: General configuration settings

    Returns:
        Updated settings
    """
    try:
        settings = config_manager.update_settings(
            litellm_settings=litellm_settings,
            general_settings=general_settings
        )

        # Trigger reload
        reload_result = await litellm_client.reload_config()
        if not reload_result.get("success"):
            logger.warning(f"Failed to reload config after settings update: {reload_result.get('error')}")

        return settings

    except Exception as e:
        logger.error(f"Error updating settings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update settings: {str(e)}"
        )
