"""Model Repository Interface - Contract for model data access."""
from abc import ABC, abstractmethod
from typing import List, Optional
from entities.model import Model


class IModelRepository(ABC):
    """
    Repository interface for Model entity.

    Defines the contract for model data access following DDD principles.
    Infrastructure layer will implement this interface.
    """

    @abstractmethod
    async def create(self, model: Model) -> Model:
        """Create a new model."""
        pass

    @abstractmethod
    async def get_by_id(self, model_id: str) -> Optional[Model]:
        """Get model by ID."""
        pass

    @abstractmethod
    async def get_by_name(self, model_name: str) -> Optional[Model]:
        """Get model by name."""
        pass

    @abstractmethod
    async def list_all(self, skip: int = 0, limit: int = 100) -> List[Model]:
        """List all models with pagination."""
        pass

    @abstractmethod
    async def list_active(self) -> List[Model]:
        """List only active models."""
        pass

    @abstractmethod
    async def update(self, model: Model) -> Model:
        """Update existing model."""
        pass

    @abstractmethod
    async def delete(self, model_id: str) -> bool:
        """Delete model by ID."""
        pass

    @abstractmethod
    async def search(self, query: str) -> List[Model]:
        """Search models by query."""
        pass
