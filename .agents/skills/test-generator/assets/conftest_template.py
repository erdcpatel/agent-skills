"""
Conftest Template — Shared fixtures for generated test suites.

Place this file in the tests/ directory. Customize fixtures
based on the project's needs.
"""
from __future__ import annotations

import pytest


# --- For FastAPI projects ---
# Uncomment and adapt for API testing:

# from fastapi.testclient import TestClient
# from app.main import app
#
# @pytest.fixture
# def client():
#     """Create a test client for the FastAPI app."""
#     return TestClient(app)


# --- Sample data fixtures ---

# @pytest.fixture
# def sample_<entity>():
#     """Create a sample <entity> for testing."""
#     return {
#         "field1": "value1",
#         "field2": "value2",
#     }


# --- Cleanup fixtures ---

# @pytest.fixture(autouse=True)
# def cleanup():
#     """Reset state before each test."""
#     yield
#     # Cleanup logic here
