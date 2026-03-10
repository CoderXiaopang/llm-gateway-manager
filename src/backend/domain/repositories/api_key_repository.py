"""API Key Repository Interface - Contract for API key data access."""
from abc import ABC, abstractmethod
from typing import List, Optional
from entities.api_key import APIKey


class IAPIKeyRepository(ABC):
    """
    Repository interface for APIKey entity.

    Defines the contract for API key data access following DDD principles.
    """

    @abstractmethod
    async def create(self, api_key: APIKey) -> APIKey:
        """Create a new API key."""
        pass

    @abstractmethod
    async def get_by_id(self, key_id: str) -> Optional[APIKey]:
        """Get API key by ID."""
        pass

    @abstractmethod
    async def get_by_value(self, key_value: str) -> Optional[APIKey]:
        """Get API key by value."""
        pass

    @abstractmethod
    async def list_all(self, skip: int = 0, limit: int = 100) -> List[APIKey]:
        """List all API keys with pagination."""
        pass

    @abstractmethod
    async def list_active(self) -> List[APIKey]:
        """List only active API keys."""
        pass

    @abstractmethod
    async def update(self, api_key: APIKey) -> APIKey:
        """Update existing API key."""
        pass

    @abstractmethod
    async def delete(self, key_id: str) -> bool:
        """Delete API key by ID."""
        pass

    @abstractmethod
    async def record_usage(self, key_id: str, cost: float) -> bool:
        """Record API usage for key."""
        pass
