"""Pydantic models for the Todo List API."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class TodoBase(BaseModel):
    """Shared fields for create and read operations."""
    title: str = Field(..., description="Title of the todo item", min_length=1, max_length=200)
    description: Optional[str] = Field(None, description="Optional detailed description")
    done: bool = Field(False, description="Whether the todo is completed")
    priority: str = Field("medium", description="Priority level: low, medium, or high")


class TodoCreate(TodoBase):
    """Fields required when creating a new todo."""
    pass


class TodoUpdate(BaseModel):
    """Fields that can be updated (all optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    done: Optional[bool] = None
    priority: Optional[str] = Field(None, description="Priority level: low, medium, or high")


class TodoResponse(TodoBase):
    """Fields returned in API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
