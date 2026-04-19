"""
Router Template

Customize this template for each entity's CRUD endpoints.
Replace <Entity>, <entity>, <entities> placeholders.
"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from app.models import <Entity>Create, <Entity>Response, <Entity>Update

router = APIRouter()

# In-memory storage (replace with database in production)
_store: dict[UUID, <Entity>Response] = {}


@router.get("/", response_model=list[<Entity>Response])
async def list_<entities>():
    """List all <entities>."""
    return list(_store.values())


@router.get("/{<entity>_id}", response_model=<Entity>Response)
async def get_<entity>(<entity>_id: UUID):
    """Get a single <entity> by ID."""
    if <entity>_id not in _store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"<Entity> {<entity>_id} not found",
        )
    return _store[<entity>_id]


@router.post("/", response_model=<Entity>Response, status_code=status.HTTP_201_CREATED)
async def create_<entity>(data: <Entity>Create):
    """Create a new <entity>."""
    item = <Entity>Response(**data.model_dump())
    _store[item.id] = item
    return item


@router.put("/{<entity>_id}", response_model=<Entity>Response)
async def update_<entity>(<entity>_id: UUID, data: <Entity>Update):
    """Update an existing <entity>."""
    if <entity>_id not in _store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"<Entity> {<entity>_id} not found",
        )
    existing = _store[<entity>_id]
    update_data = data.model_dump(exclude_unset=True)
    updated = existing.model_copy(update=update_data)
    _store[<entity>_id] = updated
    return updated


@router.delete("/{<entity>_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_<entity>(<entity>_id: UUID):
    """Delete a <entity>."""
    if <entity>_id not in _store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"<Entity> {<entity>_id} not found",
        )
    del _store[<entity>_id]
