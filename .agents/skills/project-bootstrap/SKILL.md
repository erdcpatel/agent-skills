---
name: project-bootstrap
description: >
  Bootstrap a complete project setup with best practices — including directory
  structure, configuration, CI/CD, README, and development environment. Use when
  the user wants to start a new project from scratch, set up a new repo, create
  project boilerplate, or initialize a development environment. Supports Python,
  FastAPI, and data projects.
compatibility: Requires Python 3.11+, git, and shell access.
license: Apache-2.0
metadata:
  author: agent-skills-demo
  version: "1.0"
  category: development
allowed-tools: Bash(git:*) Bash(python3:*) Read
---

# Project Bootstrap

Generate a complete, production-ready project setup from a description.

## When to Use

Use this skill when:
- The user wants to create a new project from scratch
- They need project boilerplate with best practices
- They want CI/CD, testing, linting, and documentation set up
- They describe a project and want it fully initialized

Do NOT use when:
- The user just wants to add a single file to an existing project
- They're asking about project structure conceptually (just answer the question)

## Supported Project Types

1. **Python Library** — Package with src layout, pytest, ruff
2. **FastAPI App** — API project with routes, models, tests
3. **Data Pipeline** — ETL project with Polars, configs, validation

## Workflow

### Step 1: Identify project type and requirements

Ask clarifying questions if needed:
- What type of project? (library, API, data pipeline)
- Project name? (will be used for directory and package name)
- Key features or entities?
- Any specific requirements? (auth, database, etc.)

### Step 2: Generate structure

Create the appropriate directory structure based on type.

#### Python Library
```
<project>/
├── src/<package>/
│   ├── __init__.py
│   └── core.py
├── tests/
│   ├── __init__.py
│   └── test_core.py
├── pyproject.toml
├── README.md
├── .gitignore
└── .github/workflows/ci.yml
```

#### FastAPI App
```
<project>/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── routes/
│   │   └── __init__.py
│   └── config.py
├── tests/
│   ├── __init__.py
│   └── test_api.py
├── pyproject.toml
├── README.md
├── Dockerfile
├── .gitignore
└── .github/workflows/ci.yml
```

#### Data Pipeline
```
<project>/
├── pipeline/
│   ├── __init__.py
│   ├── ingest.py
│   ├── transform.py
│   └── validate.py
├── configs/
│   └── default.yaml
├── tests/
│   └── test_pipeline.py
├── data/
│   └── .gitkeep
├── pyproject.toml
├── README.md
├── .gitignore
└── .github/workflows/ci.yml
```

### Step 3: Generate configuration files

Always include:
- `pyproject.toml` with project metadata, dependencies, ruff config, and pytest config
- `.gitignore` for Python projects
- `README.md` with project description, setup instructions, and usage examples

### Step 4: Initialize git

```bash
cd <project> && git init && git add . && git commit -m "Initial project setup"
```

### Step 5: Validate

Verify the project:
1. Check all files exist
2. Verify Python syntax is valid
3. Confirm imports work
4. Run `python -m pytest tests/ --co` to verify test collection

### Step 6: Present result

Show:
1. Generated file tree
2. Setup instructions
3. Development workflow commands

## Quality Checklist

Before presenting the result, verify:
- [ ] All `__init__.py` files are in place
- [ ] `pyproject.toml` has correct package name and version
- [ ] `.gitignore` covers common Python artifacts
- [ ] README has clear setup instructions
- [ ] At least one test file exists with a passing test
- [ ] Import paths are consistent

## Gotchas

- Use `src/<package>` layout for libraries (avoids import confusion with local dirs)
- Use `app/` layout for FastAPI apps (matches uvicorn convention `app.main:app`)
- `pyproject.toml` should use `[project]` table (PEP 621), not `[tool.setuptools]`
- Always include `py.typed` marker in library packages for type checker support
- Git init should happen after all files are generated (single clean commit)
