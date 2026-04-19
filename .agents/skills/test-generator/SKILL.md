---
name: test-generator
description: >
  Analyze Python source code and generate pytest test files with meaningful
  test cases. Use when the user asks to "write tests", "generate tests",
  "add unit tests", "test this code", "create a test suite", or mentions
  pytest. Works with plain Python modules and FastAPI applications.
compatibility: Requires Python 3.11+ and pytest.
metadata:
  author: agent-skills-demo
  version: "1.0"
---

# Test Generator

Analyze Python source code and generate comprehensive pytest test suites.

## When to Use

Use this skill when:
- The user asks to write or generate tests for Python code
- They want unit tests for functions, classes, or API endpoints
- They need a test suite for a FastAPI application
- They want to verify existing code with automated tests

## Workflow

### Step 1: Discover testable code

Run the discovery script to find functions and classes:

```bash
python3 scripts/discover.py <source_path>
```

The script analyzes Python files and outputs JSON listing:
- Functions with their signatures and docstrings
- Classes with their methods
- FastAPI route handlers (if detected)
- Import dependencies

### Step 2: Generate test files

Using the discovery output and the templates in `assets/`, generate test files:

1. Use `assets/test_template.py` as the base pattern for test functions
2. Use `assets/conftest_template.py` for shared fixtures
3. For FastAPI apps, use the TestClient pattern from `references/pytest-patterns.md`

Generate tests following these rules:
- One test file per source module (`test_<module>.py`)
- At least one test per public function
- Include happy path, edge cases, and error cases
- Use descriptive test names: `test_<function>_<scenario>`
- Add docstrings explaining what each test verifies

### Step 3: Validate tests

Run the validation script to verify tests are syntactically valid and can be collected:

```bash
bash scripts/validate_tests.sh <test_dir>
```

If validation fails:
1. Read the error message
2. Fix the generated test code
3. Re-validate
4. **Only proceed when validation passes**

### Step 4: Present results

Show the user:
1. List of discovered source functions/classes
2. Generated test file tree
3. How to run: `python -m pytest tests/ -v`
4. Coverage summary (what's tested vs what's not)

## Test Patterns

See `references/pytest-patterns.md` for common patterns including:
- Parameterized tests
- FastAPI TestClient usage
- Exception testing
- Fixture patterns

## Gotchas

- Always use `from __future__ import annotations` in generated test files
- For FastAPI apps, import the `app` object and create a TestClient
- Don't test private methods (those starting with `_`) unless explicitly asked
- Generated tests should use `assert` statements, not `unittest` style
- If the source uses Pydantic models, test validation (valid + invalid inputs)
- Keep fixtures in `conftest.py` if shared across multiple test files
