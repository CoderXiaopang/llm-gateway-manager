"""
LiteLLM Client for API communication
Handles health checks and reload operations
"""
import os
import httpx
from typing import Optional, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class LiteLLMClient:
    """Client for communicating with LiteLLM management API"""

    def __init__(self, base_url: Optional[str] = None, master_key: Optional[str] = None):
        """
        Initialize LiteLLM client

        Args:
            base_url: LiteLLM API base URL (default: http://0.0.0.0:4000)
            master_key: LiteLLM master key for authentication
        """
        self.base_url = base_url or os.getenv("LITELLM_API_URL", "http://0.0.0.0:4000")
        self.master_key = master_key or os.getenv("LITELLM_MASTER_KEY", "sk-1234")
        self.timeout = httpx.Timeout(30.0, connect=10.0)

        # Remove trailing slash
        self.base_url = self.base_url.rstrip('/')

    def _get_headers(self) -> Dict[str, str]:
        """Get authentication headers"""
        return {
            "Authorization": f"Bearer {self.master_key}",
            "Content-Type": "application/json"
        }

    async def health_check(self) -> Dict[str, Any]:
        """
        Check LiteLLM health status

        Returns:
            Health status information
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/health",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    data = response.json()
                    return {
                        "healthy": True,
                        "status": "ok",
                        "timestamp": datetime.now(),
                        "data": data
                    }
                else:
                    return {
                        "healthy": False,
                        "status": "error",
                        "status_code": response.status_code,
                        "timestamp": datetime.now()
                    }
        except httpx.ConnectError as e:
            logger.error(f"Connection error during health check: {e}")
            return {
                "healthy": False,
                "status": "connection_error",
                "error": str(e),
                "timestamp": datetime.now()
            }
        except Exception as e:
            logger.error(f"Error during health check: {e}")
            return {
                "healthy": False,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now()
            }

    async def reload_config(self) -> Dict[str, Any]:
        """
        Trigger LiteLLM configuration reload

        Returns:
            Reload operation result
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # LiteLLM uses /config/reload endpoint
                response = await client.post(
                    f"{self.base_url}/config/reload",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "message": "Configuration reloaded successfully",
                        "timestamp": datetime.now(),
                        "data": data
                    }
                else:
                    error_data = response.text
                    try:
                        error_data = response.json()
                    except:
                        pass

                    return {
                        "success": False,
                        "message": f"Reload failed with status {response.status_code}",
                        "error": error_data,
                        "timestamp": datetime.now()
                    }
        except Exception as e:
            logger.error(f"Error during config reload: {e}")
            return {
                "success": False,
                "message": "Failed to reload configuration",
                "error": str(e),
                "timestamp": datetime.now()
            }

    async def get_models(self) -> Dict[str, Any]:
        """
        Get list of models from LiteLLM

        Returns:
            Models list from LiteLLM
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/v1/models",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "models": data.get("data", []),
                        "timestamp": datetime.now()
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Failed to get models: {response.status_code}",
                        "timestamp": datetime.now()
                    }
        except Exception as e:
            logger.error(f"Error getting models: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now()
            }

    async def test_model(self, model_name: str, prompt: str = "Hello, how are you?",
                        max_tokens: int = 100) -> Dict[str, Any]:
        """
        Test a model with a simple completion request

        Args:
            model_name: Model to test
            prompt: Test prompt
            max_tokens: Maximum tokens to generate

        Returns:
            Test result with response and latency
        """
        try:
            start_time = datetime.now()

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/v1/chat/completions",
                    headers=self._get_headers(),
                    json={
                        "model": model_name,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": max_tokens
                    }
                )

                latency_ms = (datetime.now() - start_time).total_seconds() * 1000

                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "model_name": model_name,
                        "response": data.get("choices", [{}])[0].get("message", {}).get("content"),
                        "latency_ms": latency_ms,
                        "metadata": {
                            "usage": data.get("usage"),
                            "model": data.get("model"),
                            "id": data.get("id")
                        }
                    }
                else:
                    error_data = response.text
                    try:
                        error_data = response.json()
                    except:
                        pass

                    return {
                        "success": False,
                        "model_name": model_name,
                        "error": f"Request failed: {error_data}",
                        "latency_ms": latency_ms
                    }
        except Exception as e:
            logger.error(f"Error testing model {model_name}: {e}")
            return {
                "success": False,
                "model_name": model_name,
                "error": str(e)
            }

    async def get_health_detailed(self) -> Dict[str, Any]:
        """
        Get detailed health information including version and uptime

        Returns:
            Detailed health information
        """
        health = await self.health_check()

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Try to get additional info from /health/readiness
                response = await client.get(
                    f"{self.base_url}/health/readiness",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    readiness_data = response.json()
                    health["readiness"] = readiness_data
        except:
            pass  # Readiness endpoint may not exist

        return health

    async def get_metrics(self) -> Dict[str, Any]:
        """
        Get LiteLLM metrics if available

        Returns:
            Metrics data
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/metrics",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    # Metrics might be in Prometheus format
                    return {
                        "success": True,
                        "metrics": response.text,
                        "timestamp": datetime.now()
                    }
                else:
                    return {
                        "success": False,
                        "error": "Metrics endpoint not available",
                        "timestamp": datetime.now()
                    }
        except Exception as e:
            logger.error(f"Error getting metrics: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now()
            }
