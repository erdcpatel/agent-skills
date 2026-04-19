# Pytest Patterns Cheatsheet

Quick reference for common pytest patterns used in generated tests.

## Basic Test Structure

```python
def test_function_name():
    """Describe what this test verifies."""
    # Arrange
    input_data = prepare_input()

    # Act
    result = function_under_test(input_data)

    # Assert
    assert result == expected_value
```

## Parameterized Tests

```python
import pytest

@pytest.mark.parametrize("input_val,expected", [
    ("hello", 5),
    ("", 0),
    ("world!", 6),
])
def test_string_length(input_val, expected):
    assert len(input_val) == expected
```

## Exception Testing

```python
import pytest

def test_raises_value_error():
    with pytest.raises(ValueError, match="invalid"):
        function_that_raises("bad_input")
```

## Fixtures

```python
@pytest.fixture
def sample_user():
    return {"name": "Alice", "email": "alice@example.com"}

def test_user_greeting(sample_user):
    result = greet(sample_user)
    assert "Alice" in result
```

## FastAPI TestClient

```python
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_list_items(client):
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_item(client):
    payload = {"title": "Test Item", "done": False}
    response = client.post("/api/v1/items", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Item"
    assert "id" in data

def test_get_not_found(client):
    response = client.get("/api/v1/items/nonexistent-id")
    assert response.status_code in (404, 422)
```

## Pydantic Model Validation

```python
import pytest
from app.models import MyModel

def test_model_valid_data():
    model = MyModel(name="Alice", age=30)
    assert model.name == "Alice"

def test_model_invalid_data():
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        MyModel(name="", age=-1)  # min_length=1, ge=0
```

## Async Tests

```python
import pytest

@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result is not None
```

Note: requires `pytest-asyncio` package.

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=app --cov-report=term-missing

# Run specific test file
python -m pytest tests/test_models.py -v

# Run tests matching a keyword
python -m pytest tests/ -k "test_create"
```
