"""
Pytest configuration and fixtures for FastAPI tests.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    """Provide a test client for API testing."""
    return TestClient(app)


@pytest.fixture(autouse=True, scope="function")
def reset_activities():
    """Reset the in-memory activity database before each test."""
    from importlib import reload

    import src.app

    reload(src.app)
    yield
    reload(src.app)
