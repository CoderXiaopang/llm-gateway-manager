"""Model Entity - Core domain model for LLM models."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class ModelStatus(str, Enum):
    """Model status enumeration."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"


class ModelProvider(str, Enum):
    """LLM Provider enumeration."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    AZURE = "azure"
    BEDROCK = "bedrock"
    VERTEX_AI = "vertex_ai"
    HUGGINGFACE = "huggingface"
    CUSTOM = "custom"


@dataclass
class Model:
    """
    Model entity representing an LLM model configuration.

    This is the core domain entity following DDD principles.
    Contains business logic and validation rules.
    """
    model_name: str
    litellm_params: Dict[str, Any]
    model_id: Optional[str] = None
    provider: ModelProvider = ModelProvider.OPENAI
    status: ModelStatus = ModelStatus.ACTIVE
    display_name: Optional[str] = None
    description: Optional[str] = None
    max_tokens: Optional[int] = None
    cost_per_1k_input: Optional[float] = None
    cost_per_1k_output: Optional[float] = None
    tags: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Validate entity after initialization."""
        self.validate()
        if not self.display_name:
            self.display_name = self.model_name

    def validate(self) -> None:
        """Validate model entity business rules."""
        if not self.model_name or not self.model_name.strip():
            raise ValueError("model_name cannot be empty")

        if not self.litellm_params:
            raise ValueError("litellm_params cannot be empty")

        if self.max_tokens is not None and self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive")

        if self.cost_per_1k_input is not None and self.cost_per_1k_input < 0:
            raise ValueError("cost_per_1k_input cannot be negative")

        if self.cost_per_1k_output is not None and self.cost_per_1k_output < 0:
            raise ValueError("cost_per_1k_output cannot be negative")

    def activate(self) -> None:
        """Activate the model."""
        self.status = ModelStatus.ACTIVE
        self.updated_at = datetime.utcnow()

    def deactivate(self) -> None:
        """Deactivate the model."""
        self.status = ModelStatus.INACTIVE
        self.updated_at = datetime.utcnow()

    def deprecate(self) -> None:
        """Mark model as deprecated."""
        self.status = ModelStatus.DEPRECATED
        self.updated_at = datetime.utcnow()

    def update_metadata(self, metadata: Dict[str, Any]) -> None:
        """Update model metadata."""
        self.metadata.update(metadata)
        self.updated_at = datetime.utcnow()

    def is_active(self) -> bool:
        """Check if model is active."""
        return self.status == ModelStatus.ACTIVE
