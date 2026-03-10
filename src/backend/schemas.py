"""
Pydantic v2 Data Models for FastAPI Backend
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class ModelEntry(BaseModel):
    """Model configuration entry"""
    model_config = ConfigDict(from_attributes=True)

    model_name: str = Field(..., description="Display name for the model")
    litellm_params: Dict[str, Any] = Field(..., description="LiteLLM parameters")
    model_info: Optional[Dict[str, Any]] = Field(default=None, description="Additional model metadata")

    @property
    def model_id(self) -> str:
        """Extract model ID from litellm_params"""
        return self.litellm_params.get("model", "")


class ModelCreate(BaseModel):
    """Request body for creating a new model"""
    model_name: str = Field(..., min_length=1, description="Display name for the model")
    provider: str = Field(..., description="Provider name (e.g., openai, anthropic)")
    model_id: str = Field(..., min_length=1, description="Provider's model ID")
    api_base: Optional[str] = Field(default=None, description="Custom API base URL")
    api_key: Optional[str] = Field(default=None, description="API key (will be stored as env var)")
    custom_params: Optional[Dict[str, Any]] = Field(default=None, description="Additional parameters")


class ModelUpdate(BaseModel):
    """Request body for updating an existing model"""
    model_name: Optional[str] = Field(default=None, description="Display name for the model")
    provider: Optional[str] = Field(default=None, description="Provider name")
    model_id: Optional[str] = Field(default=None, description="Provider's model ID")
    api_base: Optional[str] = Field(default=None, description="Custom API base URL")
    api_key: Optional[str] = Field(default=None, description="API key")
    custom_params: Optional[Dict[str, Any]] = Field(default=None, description="Additional parameters")


class ModelTestRequest(BaseModel):
    """Request body for testing a model"""
    model_name: str = Field(..., description="Model name to test")
    prompt: str = Field(default="Hello, how are you?", description="Test prompt")
    max_tokens: int = Field(default=100, ge=1, le=4096, description="Maximum tokens to generate")


class ModelTestResponse(BaseModel):
    """Response for model testing"""
    success: bool
    model_name: str
    response: Optional[str] = None
    latency_ms: Optional[float] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class LogEntry(BaseModel):
    """Log entry from LiteLLM database"""
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    call_type: str
    api_key: Optional[str] = None
    cache_hit: Optional[str] = None
    startTime: datetime
    endTime: datetime
    model: str
    user: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    cache_key: Optional[str] = None
    spend: float = 0.0
    total_tokens: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    request_tags: Optional[List[str]] = None
    end_user: Optional[str] = None
    api_base: Optional[str] = None

    @property
    def duration_ms(self) -> float:
        """Calculate request duration in milliseconds"""
        return (self.endTime - self.startTime).total_seconds() * 1000


class LogFilter(BaseModel):
    """Filter parameters for log queries"""
    model: Optional[str] = Field(default=None, description="Filter by model name")
    user: Optional[str] = Field(default=None, description="Filter by user")
    start_time: Optional[datetime] = Field(default=None, description="Filter from start time")
    end_time: Optional[datetime] = Field(default=None, description="Filter to end time")
    call_type: Optional[str] = Field(default=None, description="Filter by call type")
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=50, ge=1, le=500, description="Items per page")


class LogStats(BaseModel):
    """Statistics from log analysis"""
    total_requests: int = 0
    total_spend: float = 0.0
    total_tokens: int = 0
    total_prompt_tokens: int = 0
    total_completion_tokens: int = 0
    avg_latency_ms: float = 0.0
    model_breakdown: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    time_period: Optional[Dict[str, datetime]] = None


class SystemStatus(BaseModel):
    """System health and status information"""
    litellm_healthy: bool
    backend_version: str = "1.0.0"
    litellm_version: Optional[str] = None
    uptime_seconds: Optional[float] = None
    total_models: int = 0
    active_requests: int = 0
    last_reload: Optional[datetime] = None
    database_connected: bool = False
    database_size_mb: Optional[float] = None


class ReloadResponse(BaseModel):
    """Response for reload operations"""
    success: bool
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)
    models_loaded: Optional[int] = None


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class SuccessResponse(BaseModel):
    """Standard success response"""
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)
