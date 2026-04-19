#!/bin/bash
# validate_project.sh — Validate a generated FastAPI project structure
#
# Usage: bash scripts/validate_project.sh <project_dir>
#
# Checks:
#   - Required files exist
#   - Python files have valid syntax
#   - requirements.txt is present and non-empty
#
# Exit codes:
#   0 — All checks passed
#   1 — Missing argument
#   2 — Project directory not found
#   3 — Validation failed

set -euo pipefail

PROJECT_DIR="${1:?Error: Project directory required. Usage: $0 <project_dir>}"

if [ ! -d "$PROJECT_DIR" ]; then
    echo "Error: Directory not found: $PROJECT_DIR" >&2
    exit 2
fi

ERRORS=0

echo "🔍 Validating project: $PROJECT_DIR"
echo "─────────────────────────────────────"

# Check required files
REQUIRED_FILES=(
    "app/__init__.py"
    "app/main.py"
    "app/models.py"
    "requirements.txt"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$PROJECT_DIR/$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file — MISSING"
        ERRORS=$((ERRORS + 1))
    fi
done

# Check Python syntax
echo ""
echo "🐍 Checking Python syntax..."
for pyfile in $(find "$PROJECT_DIR" -name "*.py" -type f); do
    if python3 -c "import ast; ast.parse(open('$pyfile').read())" 2>/dev/null; then
        echo "  ✅ $(basename $pyfile) — valid syntax"
    else
        echo "  ❌ $(basename $pyfile) — SYNTAX ERROR"
        ERRORS=$((ERRORS + 1))
    fi
done

# Check requirements.txt
if [ -f "$PROJECT_DIR/requirements.txt" ]; then
    if [ -s "$PROJECT_DIR/requirements.txt" ]; then
        DEPS=$(wc -l < "$PROJECT_DIR/requirements.txt" | tr -d ' ')
        echo ""
        echo "📦 requirements.txt: $DEPS dependencies listed"
    else
        echo ""
        echo "  ❌ requirements.txt is empty"
        ERRORS=$((ERRORS + 1))
    fi
fi

# Check for routes directory
if [ -d "$PROJECT_DIR/app/routes" ]; then
    ROUTE_COUNT=$(find "$PROJECT_DIR/app/routes" -name "*.py" ! -name "__init__.py" | wc -l | tr -d ' ')
    echo "🛣️  Routes: $ROUTE_COUNT route file(s) found"
else
    echo "⚠️  No routes/ directory found"
fi

echo ""
echo "─────────────────────────────────────"
if [ $ERRORS -eq 0 ]; then
    echo "✅ All checks passed!"
    exit 0
else
    echo "❌ $ERRORS check(s) failed"
    exit 3
fi
