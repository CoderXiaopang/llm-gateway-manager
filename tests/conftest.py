"""Pytest configuration and fixtures."""
import pytest
from typing import Generator
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> Generator:
    """FastAPI test client fixture."""
    # Will be implemented when main.py is created
    yield None


@pytest.fixture
def test_db() -> Generator:
    """Test database fixture."""
    # Will be implemented with database setup
    yield None
