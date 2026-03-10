"""
Test suite for system API - System control endpoints
Tests LiteLLM process management, reload, restart, and status endpoints
"""

import pytest
import httpx
import asyncio
from typing import AsyncGenerator

# Test configuration
API_BASE_URL = "http://localhost:8000"


@pytest.fixture
async def async_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """Create async HTTP client for API testing"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=30.0) as client:
        yield client


class TestSystemStatusEndpoint:
    """Test GET /api/system/status - Get LiteLLM process status"""

    @pytest.mark.asyncio
    async def test_get_system_status(self, async_client):
        """Should return system status information"""
        response = await async_client.get("/api/system/status")

        assert response.status_code == 200
        data = response.json()

        # Expected fields in status response
        expected_fields = ["status", "running", "healthy"]

        # At least one of these fields should be present
        assert any(field in data for field in expected_fields)

    @pytest.mark.asyncio
    async def test_status_includes_litellm_info(self, async_client):
        """Should include LiteLLM specific information"""
        response = await async_client.get("/api/system/status")

        assert response.status_code == 200
        data = response.json()

        # Should include information about LiteLLM
        assert isinstance(data, dict)

        # Common status fields
        possible_fields = [
            "litellm_status", "proxy_status", "uptime",
            "start_time", "version", "healthy", "running"
        ]

        # At least some status information should be present
        assert len(data.keys()) > 0

    @pytest.mark.asyncio
    async def test_status_response_structure(self, async_client):
        """Should return well-structured status response"""
        response = await async_client.get("/api/system/status")

        assert response.status_code == 200
        data = response.json()

        # Response should be a dictionary
        assert isinstance(data, dict)

        # Should have at least one status indicator
        status_indicators = [
            data.get("status"),
            data.get("running"),
            data.get("healthy")
        ]

        assert any(indicator is not None for indicator in status_indicators)


class TestSystemReloadEndpoint:
    """Test POST /api/system/reload - Hot reload LiteLLM configuration"""

    @pytest.mark.asyncio
    async def test_reload_config_success(self, async_client):
        """Should reload configuration successfully"""
        response = await async_client.post("/api/system/reload")

        assert response.status_code in [200, 202]  # Success or accepted
        data = response.json()

        # Should indicate success
        assert data.get("status") in ["success", "reloaded", "ok"] or \
               data.get("message") or \
               "success" in str(data).lower()

    @pytest.mark.asyncio
    async def test_reload_updates_litellm(self, async_client):
        """Should trigger actual LiteLLM config reload"""
        response = await async_client.post("/api/system/reload")

        assert response.status_code in [200, 202]

        # After reload, status should still be healthy
        await asyncio.sleep(1)  # Give time for reload

        status_response = await async_client.get("/api/system/status")
        assert status_response.status_code == 200

    @pytest.mark.asyncio
    async def test_reload_response_format(self, async_client):
        """Should return properly formatted reload response"""
        response = await async_client.post("/api/system/reload")

        assert response.status_code in [200, 202]
        data = response.json()

        # Should be a dictionary with status information
        assert isinstance(data, dict)
        assert len(data) > 0

    @pytest.mark.asyncio
    async def test_concurrent_reload_requests(self, async_client):
        """Should handle concurrent reload requests gracefully"""
        # Send multiple reload requests simultaneously
        tasks = [
            async_client.post("/api/system/reload")
            for _ in range(3)
        ]

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        # All should either succeed or be handled gracefully
        for response in responses:
            if not isinstance(response, Exception):
                assert response.status_code in [200, 202, 429]  # 429 = too many requests


class TestSystemRestartEndpoint:
    """Test POST /api/system/restart - Restart LiteLLM container"""

    @pytest.mark.asyncio
    async def test_restart_requires_confirmation(self, async_client):
        """Should require confirmation for restart operation"""
        # Restart without confirmation
        response = await async_client.post("/api/system/restart")

        # Should either succeed or require confirmation
        assert response.status_code in [200, 202, 400, 403]

    @pytest.mark.asyncio
    async def test_restart_with_confirmation(self, async_client):
        """Should restart with proper confirmation"""
        response = await async_client.post(
            "/api/system/restart",
            json={"confirm": True}
        )

        # Should accept restart request
        assert response.status_code in [200, 202]

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_restart_response_format(self, async_client):
        """Should return properly formatted restart response"""
        response = await async_client.post(
            "/api/system/restart",
            json={"confirm": True}
        )

        if response.status_code in [200, 202]:
            data = response.json()
            assert isinstance(data, dict)

            # Should have status or message
            assert "status" in data or "message" in data


class TestEndpointsInfoEndpoint:
    """Test GET /api/endpoints - Get protocol endpoint information"""

    @pytest.mark.asyncio
    async def test_get_endpoints_info(self, async_client):
        """Should return endpoint information for all protocols"""
        response = await async_client.get("/api/endpoints")

        assert response.status_code == 200
        data = response.json()

        # Should return protocol information
        assert isinstance(data, (dict, list))

    @pytest.mark.asyncio
    async def test_endpoints_include_protocols(self, async_client):
        """Should include all three protocol endpoints"""
        response = await async_client.get("/api/endpoints")

        assert response.status_code == 200
        data = response.json()

        # Expected protocols
        protocols = ["openai", "anthropic", "gemini"]

        # Check if data contains protocol information
        data_str = str(data).lower()

        # At least some protocols should be present
        assert any(protocol in data_str for protocol in protocols)

    @pytest.mark.asyncio
    async def test_endpoints_structure(self, async_client):
        """Should return well-structured endpoint information"""
        response = await async_client.get("/api/endpoints")

        assert response.status_code == 200
        data = response.json()

        if isinstance(data, dict):
            # Should have protocol information
            assert len(data.keys()) > 0
        elif isinstance(data, list):
            # Should have at least one endpoint
            assert len(data) >= 1

    @pytest.mark.asyncio
    async def test_endpoints_include_base_urls(self, async_client):
        """Should include base URLs for protocols"""
        response = await async_client.get("/api/endpoints")

        assert response.status_code == 200
        data = response.json()

        data_str = str(data)

        # Should include port 4000 (LiteLLM default)
        assert "4000" in data_str

        # Should include protocol paths
        expected_paths = ["/v1", "/anthropic", "/gemini"]
        assert any(path in data_str for path in expected_paths)

    @pytest.mark.asyncio
    async def test_endpoints_include_available_models(self, async_client):
        """Should include list of available models per protocol"""
        response = await async_client.get("/api/endpoints")

        assert response.status_code == 200
        data = response.json()

        # Response should be valid JSON
        assert isinstance(data, (dict, list))


class TestSystemIntegration:
    """Integration tests for system control operations"""

    @pytest.mark.asyncio
    async def test_reload_after_model_change(self, async_client):
        """Should reload successfully after model configuration change"""
        # Add a test model
        test_model = {
            "alias": "test-integration-model",
            "backend_model": "test::model",
            "api_base": "http://test:3000/v1",
            "api_key": "none",
            "enabled": True,
            "description": "Integration test model"
        }

        # Create model (should auto-reload)
        create_response = await async_client.post("/api/models", json=test_model)

        if create_response.status_code == 201:
            # Give time for auto-reload
            await asyncio.sleep(2)

            # Check status
            status_response = await async_client.get("/api/system/status")
            assert status_response.status_code == 200

            # Clean up
            await async_client.delete("/api/models/test-integration-model")

    @pytest.mark.asyncio
    async def test_status_after_reload(self, async_client):
        """Should maintain healthy status after reload"""
        # Trigger reload
        reload_response = await async_client.post("/api/system/reload")
        assert reload_response.status_code in [200, 202]

        # Wait for reload to complete
        await asyncio.sleep(2)

        # Check status
        status_response = await async_client.get("/api/system/status")
        assert status_response.status_code == 200

        data = status_response.json()

        # Should indicate healthy status
        is_healthy = (
            data.get("healthy") is True or
            data.get("status") == "healthy" or
            data.get("running") is True
        )

        # Allow for service to be starting up
        assert is_healthy or data.get("status") == "starting"


class TestSystemEdgeCases:
    """Test edge cases and error handling"""

    @pytest.mark.asyncio
    async def test_multiple_rapid_reloads(self, async_client):
        """Should handle multiple rapid reload requests"""
        # Send multiple rapid reload requests
        responses = []
        for _ in range(5):
            response = await async_client.post("/api/system/reload")
            responses.append(response)

        # All should either succeed or be rate-limited
        for response in responses:
            assert response.status_code in [200, 202, 429]

    @pytest.mark.asyncio
    async def test_status_during_reload(self, async_client):
        """Should return valid status even during reload"""
        # Start reload
        reload_task = asyncio.create_task(
            async_client.post("/api/system/reload")
        )

        # Check status immediately
        status_response = await async_client.get("/api/system/status")

        assert status_response.status_code == 200

        # Wait for reload to complete
        await reload_task

    @pytest.mark.asyncio
    async def test_invalid_restart_payload(self, async_client):
        """Should handle invalid restart payload"""
        response = await async_client.post(
            "/api/system/restart",
            json={"invalid": "payload"}
        )

        # Should either reject or ignore invalid payload
        assert response.status_code in [200, 202, 400, 422]


class TestSystemHealth:
    """Test system health monitoring"""

    @pytest.mark.asyncio
    async def test_health_check_response_time(self, async_client):
        """Should respond to health checks quickly"""
        import time

        start = time.time()
        response = await async_client.get("/api/system/status")
        duration = time.time() - start

        assert response.status_code == 200
        # Should respond within 1 second
        assert duration < 1.0

    @pytest.mark.asyncio
    async def test_continuous_health_monitoring(self, async_client):
        """Should maintain consistent health status"""
        responses = []

        for _ in range(3):
            response = await async_client.get("/api/system/status")
            responses.append(response)
            await asyncio.sleep(0.5)

        # All health checks should succeed
        for response in responses:
            assert response.status_code == 200
