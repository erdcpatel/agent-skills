"""CRUD route handlers for Todo items."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from app.database import todos
from app.models import TodoCreate, TodoResponse, TodoUpdate

router = APIRouter()


@router.get("", response_model=List[TodoResponse])
async def list_todos(
    done: Optional[bool] = Query(None, description="Filter by completion status"),
    priority: Optional[str] = Query(None, description="Filter by priority: low, medium, high"),
):
    """List all todos, with optional filtering by status or priority."""
    items = list(todos.values())

    if done is not None:
        items = [t for t in items if t.done == done]
    if priority is not None:
        items = [t for t in items if t.priority == priority]

    return items


@router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(todo_id: UUID):
    """Get a single todo by ID."""
    if todo_id not in todos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo {todo_id} not found",
        )
    return todos[todo_id]


@router.post("", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(data: TodoCreate):
    """Create a new todo item."""
    if data.priority not in ("low", "medium", "high"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Priority must be one of: low, medium, high",
        )
    item = TodoResponse(**data.model_dump())
    todos[item.id] = item
    return item


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(todo_id: UUID, data: TodoUpdate):
    """Update an existing todo item."""
    if todo_id not in todos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo {todo_id} not found",
        )
    existing = todos[todo_id]
    update_data = data.model_dump(exclude_unset=True)
    if "priority" in update_data and update_data["priority"] not in ("low", "medium", "high"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Priority must be one of: low, medium, high",
        )
    update_data["updated_at"] = datetime.now()
    updated = existing.model_copy(update=update_data)
    todos[todo_id] = updated
    return updated


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(todo_id: UUID):
    """Delete a todo item."""
    if todo_id not in todos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo {todo_id} not found",
        )
    del todos[todo_id]
