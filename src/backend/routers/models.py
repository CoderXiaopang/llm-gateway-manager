"""
Models Router - CRUD operations for model management
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
import logging

from schemas import (
    ModelEntry, ModelCreate, ModelUpdate, ModelTestRequest, ModelTestResponse,
    SuccessResponse, ErrorResponse
)
from services.config_manager import ConfigManager
from services.litellm_client import LiteLLMClient

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/models", tags=["models"])

# Initialize services
config_manager = ConfigManager()
litellm_client = LiteLLMClient()


@router.get("/", response_model=List[ModelEntry])
async def list_models():
    """
    Get all configured models

    Returns:
        List of all models in configuration
    """
    try:
        models = config_manager.get_models()
        return [ModelEntry(**model) for model in models]
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list models: {str(e)}"
        )


@router.get("/{model_name}", response_model=ModelEntry)
async def get_model(model_name: str):
    """
    Get a specific model by name

    Args:
        model_name: Name of the model to retrieve

    Returns:
        Model configuration
    """
    try:
        model = config_manager.get_model(model_name)
        if model is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model '{model_name}' not found"
            )
        return ModelEntry(**model)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting model {model_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get model: {str(e)}"
        )


@router.post("/", response_model=ModelEntry, status_code=status.HTTP_201_CREATED)
async def create_model(model_data: ModelCreate):
    """
    Create a new model configuration

    Args:
        model_data: Model creation data

    Returns:
        Created model configuration
    """
    try:
        # Add model to configuration
        model = config_manager.add_model(
            model_name=model_data.model_name,
            provider=model_data.provider,
            model_id=model_data.model_id,
            api_base=model_data.api_base,
            api_key=model_data.api_key,
            custom_params=model_data.custom_params
        )

        # Trigger LiteLLM reload
        reload_result = await litellm_client.reload_config()
        if not reload_result.get("success"):
            logger.warning(f"Failed to reload LiteLLM config: {reload_result.get('error')}")

        return ModelEntry(**model)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creating model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create model: {str(e)}"
        )


@router.put("/{model_name}", response_model=ModelEntry)
async def update_model(model_name: str, model_data: ModelUpdate):
    """
    Update an existing model

    Args:
        model_name: Name of the model to update
        model_data: Updated model data

    Returns:
        Updated model configuration
    """
    try:
        # Build updates dictionary
        updates = {}
        if model_data.model_name is not None:
            updates["model_name"] = model_data.model_name
        if model_data.provider is not None:
            updates["provider"] = model_data.provider
        if model_data.model_id is not None:
            updates["model_id"] = model_data.model_id
        if model_data.api_base is not None:
            updates["api_base"] = model_data.api_base
        if model_data.api_key is not None:
            updates["api_key"] = model_data.api_key
        if model_data.custom_params is not None:
            updates["custom_params"] = model_data.custom_params

        # Update model
        model = config_manager.update_model(model_name, **updates)

        # Trigger LiteLLM reload
        reload_result = await litellm_client.reload_config()
        if not reload_result.get("success"):
            logger.warning(f"Failed to reload LiteLLM config: {reload_result.get('error')}")

        return ModelEntry(**model)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating model {model_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update model: {str(e)}"
        )


@router.delete("/{model_name}", response_model=SuccessResponse)
async def delete_model(model_name: str):
    """
    Delete a model from configuration

    Args:
        model_name: Name of the model to delete

    Returns:
        Success response
    """
    try:
        deleted = config_manager.delete_model(model_name)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model '{model_name}' not found"
            )

        # Trigger LiteLLM reload
        reload_result = await litellm_client.reload_config()
        if not reload_result.get("success"):
            logger.warning(f"Failed to reload LiteLLM config: {reload_result.get('error')}")

        return SuccessResponse(
            success=True,
            message=f"Model '{model_name}' deleted successfully"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting model {model_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete model: {str(e)}"
        )


@router.post("/test", response_model=ModelTestResponse)
async def test_model(test_request: ModelTestRequest):
    """
    Test a model with a sample prompt

    Args:
        test_request: Test request with model name and prompt

    Returns:
        Test results including response and latency
    """
    try:
        # Verify model exists
        model = config_manager.get_model(test_request.model_name)
        if model is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model '{test_request.model_name}' not found"
            )

        # Test the model
        result = await litellm_client.test_model(
            model_name=test_request.model_name,
            prompt=test_request.prompt,
            max_tokens=test_request.max_tokens
        )

        return ModelTestResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error testing model {test_request.model_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test model: {str(e)}"
        )


@router.get("/litellm/active", response_model=List[dict])
async def get_active_models():
    """
    Get currently active models from LiteLLM instance

    Returns:
        List of active models from LiteLLM
    """
    try:
        result = await litellm_client.get_models()

        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to get active models: {result.get('error')}"
            )

        return result.get("models", [])

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting active models: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get active models: {str(e)}"
        )
