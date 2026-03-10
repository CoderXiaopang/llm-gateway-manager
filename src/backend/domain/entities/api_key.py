"""API Key Entity - Core domain model for API keys."""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import secrets


class KeyStatus(str, Enum):
    """API Key status enumeration."""
    ACTIVE = "active"
    REVOKED = "revoked"
    EXPIRED = "expired"


@dataclass
class APIKey:
    """
    API Key entity for managing access to the LLM Gateway.

    Contains business logic for key generation, validation, and lifecycle.
    """
    key_name: str
    key_id: Optional[str] = None
    key_value: Optional[str] = None
    status: KeyStatus = KeyStatus.ACTIVE
    allowed_models: List[str] = field(default_factory=list)
    rate_limit: Optional[int] = None
    budget_limit: Optional[float] = None
    current_usage: float = 0.0
    expires_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    last_used_at: Optional[datetime] = None

    def __post_init__(self):
        """Generate key value if not provided."""
        if not self.key_value:
            self.key_value = self.generate_key()
        self.validate()

    @staticmethod
    def generate_key(prefix: str = "sk-llmgw") -> str:
        """Generate a secure API key."""
        random_part = secrets.token_urlsafe(32)
        return f"{prefix}-{random_part}"

    def validate(self) -> None:
        """Validate API key business rules."""
        if not self.key_name or not self.key_name.strip():
            raise ValueError("key_name cannot be empty")

        if self.rate_limit is not None and self.rate_limit <= 0:
            raise ValueError("rate_limit must be positive")

        if self.budget_limit is not None and self.budget_limit <= 0:
            raise ValueError("budget_limit must be positive")

        if self.current_usage < 0:
            raise ValueError("current_usage cannot be negative")

    def is_valid(self) -> bool:
        """Check if API key is valid and can be used."""
        if self.status != KeyStatus.ACTIVE:
            return False

        if self.expires_at and datetime.utcnow() > self.expires_at:
            self.status = KeyStatus.EXPIRED
            return False

        if self.budget_limit and self.current_usage >= self.budget_limit:
            return False

        return True

    def revoke(self) -> None:
        """Revoke the API key."""
        self.status = KeyStatus.REVOKED
        self.updated_at = datetime.utcnow()

    def record_usage(self, cost: float) -> None:
        """Record API usage."""
        self.current_usage += cost
        self.last_used_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def can_access_model(self, model_name: str) -> bool:
        """Check if key can access specific model."""
        if not self.allowed_models:
            return True
        return model_name in self.allowed_models

    def set_expiration(self, days: int) -> None:
        """Set expiration date."""
        self.expires_at = datetime.utcnow() + timedelta(days=days)
        self.updated_at = datetime.utcnow()
