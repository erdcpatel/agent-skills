"""In-memory database store for the Todo API."""
from __future__ import annotations

from typing import Dict
from uuid import UUID

from app.models import TodoResponse

# In-memory storage — replace with a real database in production
todos: Dict[UUID, TodoResponse] = {}
