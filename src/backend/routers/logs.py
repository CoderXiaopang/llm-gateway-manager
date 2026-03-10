"""
Logs Router - Query and analyze LiteLLM request logs
"""
from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime
import aiosqlite
import os
import logging
from pathlib import Path

from schemas import LogEntry, LogFilter, LogStats

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/logs", tags=["logs"])


def get_db_path() -> str:
    """Get path to LiteLLM database"""
    db_path = os.getenv("LITELLM_DB_PATH", "./litellm.db")
    return db_path


async def get_db_connection():
    """Get async database connection"""
    db_path = get_db_path()

    if not Path(db_path).exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")

    conn = await aiosqlite.connect(db_path)
    conn.row_factory = aiosqlite.Row
    return conn


@router.get("/", response_model=dict)
async def get_logs(
    model: Optional[str] = Query(None, description="Filter by model name"),
    user: Optional[str] = Query(None, description="Filter by user"),
    start_time: Optional[datetime] = Query(None, description="Filter from start time"),
    end_time: Optional[datetime] = Query(None, description="Filter to end time"),
    call_type: Optional[str] = Query(None, description="Filter by call type"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=500, description="Items per page")
):
    """
    Query request logs with filtering and pagination

    Returns:
        Paginated log entries with metadata
    """
    try:
        conn = await get_db_connection()

        # Build query
        query = "SELECT * FROM LiteLLM_SpendLogs WHERE 1=1"
        params = []

        if model:
            query += " AND model = ?"
            params.append(model)

        if user:
            query += " AND user = ?"
            params.append(user)

        if start_time:
            query += " AND startTime >= ?"
            params.append(start_time.isoformat())

        if end_time:
            query += " AND endTime <= ?"
            params.append(end_time.isoformat())

        if call_type:
            query += " AND call_type = ?"
            params.append(call_type)

        # Get total count
        count_query = f"SELECT COUNT(*) as count FROM ({query})"
        async with conn.execute(count_query, params) as cursor:
            row = await cursor.fetchone()
            total = row["count"] if row else 0

        # Add pagination
        offset = (page - 1) * page_size
        query += f" ORDER BY startTime DESC LIMIT ? OFFSET ?"
        params.extend([page_size, offset])

        # Fetch logs
        logs = []
        async with conn.execute(query, params) as cursor:
            async for row in cursor:
                log_data = {
                    "request_id": row["request_id"],
                    "call_type": row["call_type"],
                    "api_key": row.get("api_key"),
                    "cache_hit": row.get("cache_hit"),
                    "startTime": datetime.fromisoformat(row["startTime"]),
                    "endTime": datetime.fromisoformat(row["endTime"]),
                    "model": row["model"],
                    "user": row.get("user"),
                    "metadata": row.get("metadata"),
                    "cache_key": row.get("cache_key"),
                    "spend": float(row.get("spend", 0)),
                    "total_tokens": int(row.get("total_tokens", 0)),
                    "prompt_tokens": int(row.get("prompt_tokens", 0)),
                    "completion_tokens": int(row.get("completion_tokens", 0)),
                    "request_tags": row.get("request_tags"),
                    "end_user": row.get("end_user"),
                    "api_base": row.get("api_base")
                }
                logs.append(log_data)

        await conn.close()

        total_pages = (total + page_size - 1) // page_size

        return {
            "logs": logs,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error querying logs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to query logs: {str(e)}"
        )


@router.get("/stats", response_model=LogStats)
async def get_log_stats(
    model: Optional[str] = Query(None, description="Filter by model name"),
    start_time: Optional[datetime] = Query(None, description="Filter from start time"),
    end_time: Optional[datetime] = Query(None, description="Filter to end time")
):
    """
    Get statistics from logs

    Returns:
        Aggregated statistics including spend, tokens, and latency
    """
    try:
        conn = await get_db_connection()

        # Build query
        query = "SELECT * FROM LiteLLM_SpendLogs WHERE 1=1"
        params = []

        if model:
            query += " AND model = ?"
            params.append(model)

        if start_time:
            query += " AND startTime >= ?"
            params.append(start_time.isoformat())

        if end_time:
            query += " AND endTime <= ?"
            params.append(end_time.isoformat())

        # Calculate statistics
        stats = {
            "total_requests": 0,
            "total_spend": 0.0,
            "total_tokens": 0,
            "total_prompt_tokens": 0,
            "total_completion_tokens": 0,
            "avg_latency_ms": 0.0,
            "model_breakdown": {},
            "time_period": None
        }

        total_latency = 0.0
        min_time = None
        max_time = None

        async with conn.execute(query, params) as cursor:
            async for row in cursor:
                stats["total_requests"] += 1
                stats["total_spend"] += float(row.get("spend", 0))
                stats["total_tokens"] += int(row.get("total_tokens", 0))
                stats["total_prompt_tokens"] += int(row.get("prompt_tokens", 0))
                stats["total_completion_tokens"] += int(row.get("completion_tokens", 0))

                # Calculate latency
                start = datetime.fromisoformat(row["startTime"])
                end = datetime.fromisoformat(row["endTime"])
                latency = (end - start).total_seconds() * 1000
                total_latency += latency

                # Track time period
                if min_time is None or start < min_time:
                    min_time = start
                if max_time is None or end > max_time:
                    max_time = end

                # Model breakdown
                model_name = row["model"]
                if model_name not in stats["model_breakdown"]:
                    stats["model_breakdown"][model_name] = {
                        "requests": 0,
                        "spend": 0.0,
                        "tokens": 0,
                        "avg_latency_ms": 0.0,
                        "total_latency": 0.0
                    }

                stats["model_breakdown"][model_name]["requests"] += 1
                stats["model_breakdown"][model_name]["spend"] += float(row.get("spend", 0))
                stats["model_breakdown"][model_name]["tokens"] += int(row.get("total_tokens", 0))
                stats["model_breakdown"][model_name]["total_latency"] += latency

        # Calculate averages
        if stats["total_requests"] > 0:
            stats["avg_latency_ms"] = total_latency / stats["total_requests"]

            for model_name in stats["model_breakdown"]:
                model_stats = stats["model_breakdown"][model_name]
                if model_stats["requests"] > 0:
                    model_stats["avg_latency_ms"] = model_stats["total_latency"] / model_stats["requests"]
                del model_stats["total_latency"]

        if min_time and max_time:
            stats["time_period"] = {
                "start": min_time,
                "end": max_time
            }

        await conn.close()

        return LogStats(**stats)

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error calculating stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate stats: {str(e)}"
        )


@router.get("/models", response_model=List[str])
async def get_logged_models():
    """
    Get list of unique models from logs

    Returns:
        List of model names that have log entries
    """
    try:
        conn = await get_db_connection()

        models = []
        async with conn.execute("SELECT DISTINCT model FROM LiteLLM_SpendLogs ORDER BY model") as cursor:
            async for row in cursor:
                models.append(row["model"])

        await conn.close()

        return models

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error getting logged models: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get logged models: {str(e)}"
        )


@router.delete("/", response_model=dict)
async def clear_logs(
    before: Optional[datetime] = Query(None, description="Delete logs before this time"),
    model: Optional[str] = Query(None, description="Delete logs for specific model only")
):
    """
    Clear logs with optional filtering

    Args:
        before: Delete logs before this timestamp
        model: Delete logs for specific model only

    Returns:
        Number of deleted records
    """
    try:
        conn = await get_db_connection()

        # Build delete query
        query = "DELETE FROM LiteLLM_SpendLogs WHERE 1=1"
        params = []

        if before:
            query += " AND endTime < ?"
            params.append(before.isoformat())

        if model:
            query += " AND model = ?"
            params.append(model)

        cursor = await conn.execute(query, params)
        deleted_count = cursor.rowcount

        await conn.commit()
        await conn.close()

        return {
            "success": True,
            "deleted": deleted_count,
            "message": f"Deleted {deleted_count} log entries"
        }

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error clearing logs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear logs: {str(e)}"
        )
