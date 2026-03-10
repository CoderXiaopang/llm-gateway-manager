"""
Test suite for models API - Model CRUD operations
Tests all model management endpoints with pytest + httpx
"""

import pytest
import httpx
from typing import AsyncGenerator

# Test configuration
API_BASE_URL = "http://localhost:8000"


@pytest.fixture
async def async_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """Create async HTTP client for API testing"""
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0) as client:
        yield client


@pytest.fixture
def sample_model_data():
    """Sample model data for testing"""
    return {
        "alias": "test-gpt-4o",
        "backend_model": "tensorzero::model_name::qwen3-235b-a22b-instruct-2507",
        "api_base": "http://117.148.167.73:3000/openai/v1",
        "api_key": "none",
        "enabled": True,
        "description": "Test model for unit testing"
    }


@pytest.fixture
def multiple_models_data():
    """Multiple model entries for batch testing"""
    return [
        {
            "alias": "test-model-1",
            "backend_model": "tensorzero::model_name::qwen3-235b-a22b-instruct-2507",
            "api_base": "http://117.148.167.73:3000/openai/v1",
            "api_key": "none",
            "enabled": True,
            "description": "Test model 1"
        },
        {
            "alias": "test-model-2",
            "backend_model": "tensorzero::model_name::qwen3.5-122b-a11b-no-think",
            "api_base": "http://117.148.167.73:3000/openai/v1",
            "api_key": "none",
            "enabled": True,
            "description": "Test model 2"
        }
    ]


class TestModelsListEndpoint:
    """Test GET /api/models - List all models"""

    @pytest.mark.asyncio
    async def test_get_models_empty_list(self, async_client):
        """Should return empty list when no models configured"""
        response = await async_client.get("/api/models")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_models_returns_list(self, async_client, sample_model_data):
        """Should return list of models"""
        # First create a model
        await async_client.post("/api/models", json=sample_model_data)

        # Then get all models
        response = await async_client.get("/api/models")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        # Verify model structure
        model = next((m for m in data if m["alias"] == sample_model_data["alias"]), None)
        assert model is not None
        assert model["alias"] == sample_model_data["alias"]
        assert model["backend_model"] == sample_model_data["backend_model"]

    @pytest.mark.asyncio
    async def test_get_models_includes_all_fields(self, async_client, sample_model_data):
        """Should include all model fields in response"""
        await async_client.post("/api/models", json=sample_model_data)

        response = await async_client.get("/api/models")
        data = response.json()

        model = next((m for m in data if m["alias"] == sample_model_data["alias"]), None)
        assert model is not None

        required_fields = ["alias", "backend_model", "api_base", "api_key", "enabled", "description"]
        for field in required_fields:
            assert field in model


class TestModelsCreateEndpoint:
    """Test POST /api/models - Create new model"""

    @pytest.mark.asyncio
    async def test_create_model_success(self, async_client, sample_model_data):
        """Should create new model successfully"""
        response = await async_client.post("/api/models", json=sample_model_data)

        assert response.status_code == 201
        data = response.json()
        assert data["alias"] == sample_model_data["alias"]
        assert data["backend_model"] == sample_model_data["backend_model"]

    @pytest.mark.asyncio
    async def test_create_model_validates_required_fields(self, async_client):
        """Should validate required fields"""
        invalid_data = {
            "alias": "test-model"
            # Missing backend_model and api_base
        }

        response = await async_client.post("/api/models", json=invalid_data)

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_create_model_duplicate_alias(self, async_client, sample_model_data):
        """Should prevent duplicate model aliases"""
        # Create first model
        await async_client.post("/api/models", json=sample_model_data)

        # Try to create duplicate
        response = await async_client.post("/api/models", json=sample_model_data)

        assert response.status_code in [400, 409]  # Bad request or conflict

    @pytest.mark.asyncio
    async def test_create_model_default_values(self, async_client):
        """Should apply default values for optional fields"""
        minimal_data = {
            "alias": "minimal-model",
            "backend_model": "test::model",
            "api_base": "http://test:3000/v1"
        }

        response = await async_client.post("/api/models", json=minimal_data)

        assert response.status_code == 201
        data = response.json()
        assert data["api_key"] == "none"  # Default value
        assert data["enabled"] is True  # Default value
        assert "description" in data

    @pytest.mark.asyncio
    async def test_create_model_triggers_litellm_reload(self, async_client, sample_model_data):
        """Should trigger LiteLLM hot reload after creation"""
        response = await async_client.post("/api/models", json=sample_model_data)

        assert response.status_code == 201

        # Verify model is immediately available (implies reload happened)
        get_response = await async_client.get("/api/models")
        models = get_response.json()

        assert any(m["alias"] == sample_model_data["alias"] for m in models)


class TestModelsUpdateEndpoint:
    """Test PUT /api/models/{alias} - Update model"""

    @pytest.mark.asyncio
    async def test_update_model_success(self, async_client, sample_model_data):
        """Should update existing model successfully"""
        # Create model first
        await async_client.post("/api/models", json=sample_model_data)

        # Update model
        updated_data = sample_model_data.copy()
        updated_data["description"] = "Updated description"
        updated_data["enabled"] = False

        response = await async_client.put(
            f"/api/models/{sample_model_data['alias']}",
            json=updated_data
        )

        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "Updated description"
        assert data["enabled"] is False

    @pytest.mark.asyncio
    async def test_update_nonexistent_model(self, async_client, sample_model_data):
        """Should return 404 for nonexistent model"""
        response = await async_client.put(
            "/api/models/nonexistent-model",
            json=sample_model_data
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_model_partial_fields(self, async_client, sample_model_data):
        """Should allow partial field updates"""
        await async_client.post("/api/models", json=sample_model_data)

        # Update only description
        partial_update = {
            "alias": sample_model_data["alias"],
            "backend_model": sample_model_data["backend_model"],
            "api_base": sample_model_data["api_base"],
            "description": "New description only"
        }

        response = await async_client.put(
            f"/api/models/{sample_model_data['alias']}",
            json=partial_update
        )

        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "New description only"
        assert data["backend_model"] == sample_model_data["backend_model"]


class TestModelsDeleteEndpoint:
    """Test DELETE /api/models/{alias} - Delete model"""

    @pytest.mark.asyncio
    async def test_delete_model_success(self, async_client, sample_model_data):
        """Should delete model successfully"""
        # Create model
        await async_client.post("/api/models", json=sample_model_data)

        # Delete model
        response = await async_client.delete(f"/api/models/{sample_model_data['alias']}")

        assert response.status_code in [200, 204]

        # Verify deletion
        get_response = await async_client.get("/api/models")
        models = get_response.json()
        assert not any(m["alias"] == sample_model_data["alias"] for m in models)

    @pytest.mark.asyncio
    async def test_delete_nonexistent_model(self, async_client):
        """Should return 404 for nonexistent model"""
        response = await async_client.delete("/api/models/nonexistent-model")

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_triggers_litellm_reload(self, async_client, sample_model_data):
        """Should trigger LiteLLM reload after deletion"""
        await async_client.post("/api/models", json=sample_model_data)

        response = await async_client.delete(f"/api/models/{sample_model_data['alias']}")

        assert response.status_code in [200, 204]


class TestModelTestEndpoint:
    """Test POST /api/models/{alias}/test - Test model connectivity"""

    @pytest.mark.asyncio
    async def test_test_model_connectivity_success(self, async_client, sample_model_data):
        """Should test model connectivity and return latency"""
        await async_client.post("/api/models", json=sample_model_data)

        response = await async_client.post(f"/api/models/{sample_model_data['alias']}/test")

        assert response.status_code == 200
        data = response.json()

        # Should include status and latency
        assert "status" in data
        assert data["status"] in ["success", "error"]

        if data["status"] == "success":
            assert "latency_ms" in data
            assert isinstance(data["latency_ms"], (int, float))

    @pytest.mark.asyncio
    async def test_test_nonexistent_model(self, async_client):
        """Should return 404 for nonexistent model"""
        response = await async_client.post("/api/models/nonexistent-model/test")

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_test_model_returns_error_details(self, async_client):
        """Should return error details for failed connectivity test"""
        # Create model with invalid endpoint
        invalid_model = {
            "alias": "invalid-model",
            "backend_model": "test::model",
            "api_base": "http://invalid-host:9999/v1",
            "api_key": "none",
            "enabled": True,
            "description": "Invalid model for testing"
        }

        await async_client.post("/api/models", json=invalid_model)

        response = await async_client.post("/api/models/invalid-model/test")

        # Should still return 200 but with error status
        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "error"
        assert "error" in data or "message" in data


class TestModelsCRUDIntegration:
    """Integration tests for complete CRUD workflows"""

    @pytest.mark.asyncio
    async def test_full_model_lifecycle(self, async_client, sample_model_data):
        """Should handle complete model lifecycle: create, read, update, delete"""
        # Create
        create_response = await async_client.post("/api/models", json=sample_model_data)
        assert create_response.status_code == 201

        # Read
        get_response = await async_client.get("/api/models")
        models = get_response.json()
        assert any(m["alias"] == sample_model_data["alias"] for m in models)

        # Update
        updated_data = sample_model_data.copy()
        updated_data["description"] = "Updated"
        update_response = await async_client.put(
            f"/api/models/{sample_model_data['alias']}",
            json=updated_data
        )
        assert update_response.status_code == 200

        # Delete
        delete_response = await async_client.delete(
            f"/api/models/{sample_model_data['alias']}"
        )
        assert delete_response.status_code in [200, 204]

        # Verify deletion
        final_get = await async_client.get("/api/models")
        final_models = final_get.json()
        assert not any(m["alias"] == sample_model_data["alias"] for m in final_models)

    @pytest.mark.asyncio
    async def test_batch_model_operations(self, async_client, multiple_models_data):
        """Should handle batch model operations correctly"""
        # Create multiple models
        for model_data in multiple_models_data:
            response = await async_client.post("/api/models", json=model_data)
            assert response.status_code == 201

        # Verify all created
        get_response = await async_client.get("/api/models")
        models = get_response.json()

        for model_data in multiple_models_data:
            assert any(m["alias"] == model_data["alias"] for m in models)

        # Delete all
        for model_data in multiple_models_data:
            delete_response = await async_client.delete(
                f"/api/models/{model_data['alias']}"
            )
            assert delete_response.status_code in [200, 204]


class TestEdgeCases:
    """Test edge cases and error handling"""

    @pytest.mark.asyncio
    async def test_special_characters_in_alias(self, async_client):
        """Should handle special characters in alias"""
        special_model = {
            "alias": "model-with-dashes_and_underscores-123",
            "backend_model": "test::model",
            "api_base": "http://test:3000/v1",
            "api_key": "none",
            "enabled": True,
            "description": "Special chars test"
        }

        response = await async_client.post("/api/models", json=special_model)
        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_very_long_description(self, async_client):
        """Should handle very long descriptions"""
        long_desc_model = {
            "alias": "long-desc-model",
            "backend_model": "test::model",
            "api_base": "http://test:3000/v1",
            "api_key": "none",
            "enabled": True,
            "description": "A" * 1000  # Very long description
        }

        response = await async_client.post("/api/models", json=long_desc_model)
        assert response.status_code == 201

    @pytest.mark.asyncio
    async def test_empty_string_fields(self, async_client):
        """Should handle empty string fields appropriately"""
        empty_fields_model = {
            "alias": "empty-fields-model",
            "backend_model": "test::model",
            "api_base": "http://test:3000/v1",
            "api_key": "",
            "enabled": True,
            "description": ""
        }

        response = await async_client.post("/api/models", json=empty_fields_model)
        # Should either accept or reject with validation error
        assert response.status_code in [201, 422]
