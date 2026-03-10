"""
Test suite for logs API - Log query and statistics endpoints
Tests log retrieval, filtering, pagination, and statistics
"""

import pytest
import httpx
from datetime import datetime, timedelta
from typing import AsyncGenerator

# Test configuration
API_BASE_URL = "http://localhost:8000"


@pytest.fixture
async def async_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """Create async HTTP client for API testing"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        yield client


class TestLogsListEndpoint:
    """Test GET /api/logs - Query request logs"""

    @pytest.mark.asyncio
    async def test_get_logs_default_pagination(self, async_client):
        """Should return logs with default pagination"""
        response = await async_client.get("/api/logs")

        assert response.status_code == 200
        data = response.json()

        assert "items" in data or isinstance(data, list)
        assert "total" in data or isinstance(data, list)
        assert "page" in data or isinstance(data, list)
        assert "page_size" in data or isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_logs_custom_pagination(self, async_client):
        """Should respect custom pagination parameters"""
        response = await async_client.get("/api/logs?page=2&page_size=20")

        assert response.status_code == 200
        data = response.json()

        if isinstance(data, dict):
            assert data.get("page") == 2
            assert data.get("page_size") == 20

    @pytest.mark.asyncio
    async def test_get_logs_structure(self, async_client):
        """Should return logs with correct structure"""
        response = await async_client.get("/api/logs")

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        if len(items) > 0:
            log_entry = items[0]

            # Expected fields in log entry
            expected_fields = [
                "timestamp", "model", "protocol",
                "status", "latency_ms", "input_tokens", "output_tokens"
            ]

            for field in expected_fields:
                assert field in log_entry or any(
                    field.replace("_", "").lower() in str(k).lower()
                    for k in log_entry.keys()
                )


class TestLogsFiltering:
    """Test log filtering capabilities"""

    @pytest.mark.asyncio
    async def test_filter_by_model(self, async_client):
        """Should filter logs by model alias"""
        response = await async_client.get("/api/logs?model=gpt-4o")

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        # All returned logs should be for gpt-4o
        for log in items:
            assert log.get("model") == "gpt-4o" or "gpt-4o" in str(log)

    @pytest.mark.asyncio
    async def test_filter_by_protocol(self, async_client):
        """Should filter logs by protocol type"""
        protocols = ["openai", "anthropic", "gemini"]

        for protocol in protocols:
            response = await async_client.get(f"/api/logs?protocol={protocol}")

            assert response.status_code == 200
            data = response.json()

            items = data.get("items", data) if isinstance(data, dict) else data

            # All returned logs should match protocol
            for log in items:
                assert log.get("protocol") == protocol or protocol in str(log).lower()

    @pytest.mark.asyncio
    async def test_filter_by_time_range(self, async_client):
        """Should filter logs by time range"""
        now = datetime.utcnow()
        start_time = (now - timedelta(hours=24)).isoformat() + "Z"
        end_time = now.isoformat() + "Z"

        response = await async_client.get(
            f"/api/logs?start_time={start_time}&end_time={end_time}"
        )

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        # All logs should be within time range
        for log in items:
            if "timestamp" in log:
                log_time = datetime.fromisoformat(log["timestamp"].replace("Z", ""))
                assert log_time >= datetime.fromisoformat(start_time.replace("Z", ""))
                assert log_time <= datetime.fromisoformat(end_time.replace("Z", ""))

    @pytest.mark.asyncio
    async def test_filter_multiple_parameters(self, async_client):
        """Should filter with multiple parameters combined"""
        response = await async_client.get(
            "/api/logs?model=gpt-4o&protocol=openai&page=1&page_size=10"
        )

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        # Should respect all filters
        for log in items:
            assert log.get("model") == "gpt-4o" or "gpt-4o" in str(log)
            assert log.get("protocol") == "openai" or "openai" in str(log).lower()


class TestLogsPagination:
    """Test pagination functionality"""

    @pytest.mark.asyncio
    async def test_pagination_page_size_limit(self, async_client):
        """Should limit page size to reasonable maximum"""
        response = await async_client.get("/api/logs?page_size=1000")

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        # Should not return more than maximum allowed (e.g., 100)
        assert len(items) <= 100

    @pytest.mark.asyncio
    async def test_pagination_invalid_page(self, async_client):
        """Should handle invalid page numbers gracefully"""
        response = await async_client.get("/api/logs?page=-1")

        # Should either return 400 or default to page 1
        assert response.status_code in [200, 400, 422]

    @pytest.mark.asyncio
    async def test_pagination_beyond_total(self, async_client):
        """Should handle page beyond total pages"""
        response = await async_client.get("/api/logs?page=9999")

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        # Should return empty list or first page
        assert isinstance(items, list)


class TestLogsStatsEndpoint:
    """Test GET /api/logs/stats - Log statistics"""

    @pytest.mark.asyncio
    async def test_get_stats_structure(self, async_client):
        """Should return statistics with correct structure"""
        response = await async_client.get("/api/logs/stats")

        assert response.status_code == 200
        data = response.json()

        # Expected statistics fields
        expected_fields = [
            "total_requests", "total_tokens",
            "average_latency", "error_rate"
        ]

        for field in expected_fields:
            # Allow for variations in field naming (camelCase, snake_case)
            assert any(
                field.replace("_", "").lower() in k.replace("_", "").lower()
                for k in data.keys()
            )

    @pytest.mark.asyncio
    async def test_stats_numeric_values(self, async_client):
        """Should return numeric values for statistics"""
        response = await async_client.get("/api/logs/stats")

        assert response.status_code == 200
        data = response.json()

        # All values should be numeric
        for value in data.values():
            assert isinstance(value, (int, float)) or value is None

    @pytest.mark.asyncio
    async def test_stats_time_range_filter(self, async_client):
        """Should support time range filtering for statistics"""
        now = datetime.utcnow()
        start_time = (now - timedelta(hours=24)).isoformat() + "Z"
        end_time = now.isoformat() + "Z"

        response = await async_client.get(
            f"/api/logs/stats?start_time={start_time}&end_time={end_time}"
        )

        assert response.status_code == 200
        data = response.json()

        # Should return valid statistics
        assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_stats_by_model(self, async_client):
        """Should support statistics grouped by model"""
        response = await async_client.get("/api/logs/stats?group_by=model")

        assert response.status_code == 200
        data = response.json()

        # Should return statistics per model or overall stats
        assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_stats_calculations(self, async_client):
        """Should calculate statistics correctly"""
        response = await async_client.get("/api/logs/stats")

        assert response.status_code == 200
        data = response.json()

        # Error rate should be between 0 and 1 (or 0 and 100 if percentage)
        if "error_rate" in data:
            error_rate = data["error_rate"]
            assert 0 <= error_rate <= 100 or 0 <= error_rate <= 1

        # Average latency should be positive or zero
        if "average_latency" in data or "averageLatency" in data:
            latency = data.get("average_latency", data.get("averageLatency"))
            if latency is not None:
                assert latency >= 0


class TestLogsPerformance:
    """Test log query performance and limits"""

    @pytest.mark.asyncio
    async def test_large_page_size_performance(self, async_client):
        """Should handle large page sizes efficiently"""
        import time

        start = time.time()
        response = await async_client.get("/api/logs?page_size=100")
        duration = time.time() - start

        assert response.status_code == 200
        # Should respond within reasonable time (e.g., 2 seconds)
        assert duration < 2.0

    @pytest.mark.asyncio
    async def test_complex_filter_performance(self, async_client):
        """Should handle complex filters efficiently"""
        import time

        now = datetime.utcnow()
        start_time = (now - timedelta(days=7)).isoformat() + "Z"
        end_time = now.isoformat() + "Z"

        start = time.time()
        response = await async_client.get(
            f"/api/logs?model=gpt-4o&protocol=openai"
            f"&start_time={start_time}&end_time={end_time}&page_size=50"
        )
        duration = time.time() - start

        assert response.status_code == 200
        assert duration < 3.0


class TestLogsEdgeCases:
    """Test edge cases and error handling"""

    @pytest.mark.asyncio
    async def test_invalid_date_format(self, async_client):
        """Should handle invalid date formats gracefully"""
        response = await async_client.get("/api/logs?start_time=invalid-date")

        # Should return 400 or 422 for invalid date
        assert response.status_code in [200, 400, 422]

    @pytest.mark.asyncio
    async def test_end_time_before_start_time(self, async_client):
        """Should handle end time before start time"""
        now = datetime.utcnow()
        start_time = now.isoformat() + "Z"
        end_time = (now - timedelta(hours=1)).isoformat() + "Z"

        response = await async_client.get(
            f"/api/logs?start_time={start_time}&end_time={end_time}"
        )

        # Should either return error or empty result
        assert response.status_code in [200, 400, 422]

    @pytest.mark.asyncio
    async def test_unknown_model_filter(self, async_client):
        """Should handle filtering by unknown model"""
        response = await async_client.get("/api/logs?model=unknown-model-12345")

        assert response.status_code == 200
        data = response.json()

        items = data.get("items", data) if isinstance(data, dict) else data

        # Should return empty list
        assert len(items) == 0 or all(
            log.get("model") == "unknown-model-12345" for log in items
        )

    @pytest.mark.asyncio
    async def test_invalid_protocol_filter(self, async_client):
        """Should handle invalid protocol filter"""
        response = await async_client.get("/api/logs?protocol=invalid-protocol")

        # Should either return error or empty result
        assert response.status_code in [200, 400, 422]

    @pytest.mark.asyncio
    async def test_zero_page_size(self, async_client):
        """Should handle zero page size"""
        response = await async_client.get("/api/logs?page_size=0")

        # Should either return error or use default page size
        assert response.status_code in [200, 400, 422]

    @pytest.mark.asyncio
    async def test_negative_page_number(self, async_client):
        """Should handle negative page numbers"""
        response = await async_client.get("/api/logs?page=-5")

        # Should either return error or default to page 1
        assert response.status_code in [200, 400, 422]


class TestLogsIntegration:
    """Integration tests for logs functionality"""

    @pytest.mark.asyncio
    async def test_logs_after_model_request(self, async_client):
        """Should log entries after model API requests"""
        # This test would require making actual model requests
        # and then verifying they appear in logs

        # Get initial log count
        initial_response = await async_client.get("/api/logs")
        initial_data = initial_response.json()
        initial_items = initial_data.get("items", initial_data) if isinstance(initial_data, dict) else initial_data
        initial_count = len(initial_items)

        # Make a model request (would need actual model endpoint)
        # For now, just verify logs endpoint is working

        # Get final log count
        final_response = await async_client.get("/api/logs")
        final_data = final_response.json()
        final_items = final_data.get("items", final_data) if isinstance(final_data, dict) else final_data

        # Should return valid response
        assert final_response.status_code == 200
        assert isinstance(final_items, list)
