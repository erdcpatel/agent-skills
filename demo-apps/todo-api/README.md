# Todo List API

A simple, fast Todo List REST API built with FastAPI.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload
```

Open **http://localhost:8000/docs** for the interactive Swagger UI.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/todos` | List all todos (filter with `?done=true` or `?priority=high`) |
| `GET` | `/api/v1/todos/{id}` | Get a single todo |
| `POST` | `/api/v1/todos` | Create a new todo |
| `PUT` | `/api/v1/todos/{id}` | Update an existing todo |
| `DELETE` | `/api/v1/todos/{id}` | Delete a todo |
| `GET` | `/health` | Health check |

## Example Usage

```bash
# Create a todo
curl -X POST http://localhost:8000/api/v1/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "priority": "high"}'

# List all todos
curl http://localhost:8000/api/v1/todos

# Filter by status
curl "http://localhost:8000/api/v1/todos?done=false"

# Update a todo
curl -X PUT http://localhost:8000/api/v1/todos/<ID> \
  -H "Content-Type: application/json" \
  -d '{"done": true}'

# Delete a todo
curl -X DELETE http://localhost:8000/api/v1/todos/<ID>
```

## Project Structure

```
todo-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entry point
│   ├── models.py         # Pydantic models
│   ├── database.py       # In-memory store
│   └── routes/
│       ├── __init__.py
│       └── todos.py      # CRUD endpoints
├── requirements.txt
└── README.md
```
