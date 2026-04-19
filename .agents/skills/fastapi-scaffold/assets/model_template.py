"""
Pydantic Model Template

Customize this template for each entity in the user's project.
Replace <Entity> and add/remove fields as needed.
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class <Entity>Base(BaseModel):
    """Shared fields for create and read operations."""
    # Add entity-specific fields here
    # name: str = Field(..., description="Name of the entity", min_length=1, max_length=100)
    # description: str | None = Field(None, description="Optional description")
    pass


class <Entity>Create(<Entity>Base):
    """Fields required when creating a new entity."""
    pass


class <Entity>Update(BaseModel):
    """Fields that can be updated (all optional)."""
    # name: str | None = None
    # description: str | None = None
    pass


class <Entity>Response(<Entity>Base):
    """Fields returned in API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
