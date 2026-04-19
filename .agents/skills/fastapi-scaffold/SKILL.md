---
name: fastapi-scaffold
description: >
  Scaffold a new FastAPI project with proper structure, models, routes, and
  configuration. Use when the user wants to create a new API, build a REST
  service, start a FastAPI project, or generate API boilerplate. Also use when
  they mention creating endpoints, CRUD operations, or web services with Python.
compatibility: Requires Python 3.11+ and uv (or pip).
metadata:
  author: agent-skills-demo
  version: "1.0"
---

# FastAPI Project Scaffold

Generate a well-structured FastAPI project from a user's description.

## Workflow Checklist

Follow this checklist in order. Mark each step as complete before moving on.

- [ ] Step 1: Understand requirements (parse user's description for entities and endpoints)
- [ ] Step 2: Create project structure
- [ ] Step 3: Generate models from `assets/model_template.py`
- [ ] Step 4: Generate routes from `assets/router_template.py`
- [ ] Step 5: Generate main app from `assets/main_template.py`
- [ ] Step 6: Create requirements.txt from `assets/requirements.txt`
- [ ] Step 7: Validate the project (run `bash scripts/validate_project.sh`)
- [ ] Step 8: Present the result with run instructions

## Step 1: Understand Requirements

Parse the user's description to identify:
- **Entities** (e.g., "todo list" → Todo entity with fields: id, title, done)
- **Endpoints** (CRUD by default: GET list, GET by id, POST create, PUT update, DELETE)
- **Special requirements** (auth, pagination, filtering, etc.)

## Step 2: Create Project Structure

Generate this directory structure in the workspace:

```
<project_name>/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entry point
│   ├── models.py         # Pydantic models
│   ├── routes/
│   │   ├── __init__.py
│   │   └── <entity>.py   # Route file per entity
│   └── database.py       # In-memory store (for demo)
├── requirements.txt
└── README.md
```

## Step 3-6: Generate Files

Use the templates in `assets/` as starting points. Adapt them based on the
user's entities and requirements. The templates show the expected patterns —
don't copy them verbatim, customize for the specific use case.

See:
- `assets/main_template.py` for app setup pattern
- `assets/model_template.py` for Pydantic model pattern
- `assets/router_template.py` for route handler pattern
- `assets/requirements.txt` for default dependencies

## Step 7: Validate

Run the validation script to check the generated project:

```bash
bash scripts/validate_project.sh <project_dir>
```

If validation fails, fix the issues and re-validate.

## Step 8: Present Result

Show the user:
1. The generated file tree
2. How to install dependencies: `pip install -r requirements.txt`
3. How to run: `uvicorn app.main:app --reload`
4. The API docs URL: `http://localhost:8000/docs`
5. Example curl commands for each endpoint

## Gotchas

- Always use `from __future__ import annotations` for forward references
- Pydantic v2 syntax: use `model_config = ConfigDict(...)` not `class Config`
- For in-memory storage, use a simple dict — no need for SQLAlchemy in demos
- Route order matters in FastAPI — put specific paths before parameterized ones
  (e.g., `/items/search` before `/items/{id}`)
- Always include proper HTTP status codes (201 for create, 204 for delete)
