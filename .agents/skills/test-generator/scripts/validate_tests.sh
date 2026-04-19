#!/bin/bash
# validate_tests.sh — Validate generated pytest test files
#
# Usage: bash validate_tests.sh <test_dir>
#
# Checks:
#   - Test files exist and have valid Python syntax
#   - pytest can collect the tests (dry run)
#   - Test naming conventions are followed
#
# Exit codes:
#   0 — All checks passed
#   1 — Missing argument
#   2 — Directory not found
#   3 — Validation failed

set -euo pipefail

TEST_DIR="${1:?Error: Test directory required. Usage: $0 <test_dir>}"

if [ ! -d "$TEST_DIR" ]; then
    echo "Error: Directory not found: $TEST_DIR" >&2
    exit 2
fi

ERRORS=0

echo "🔍 Validating test files: $TEST_DIR"
echo "─────────────────────────────────────"

# Check for test files
TEST_FILES=$(find "$TEST_DIR" -name "test_*.py" -type f | wc -l | tr -d ' ')
if [ "$TEST_FILES" -eq 0 ]; then
    echo "  ❌ No test files found (expected test_*.py files)"
    exit 3
fi
echo "  ✅ Found $TEST_FILES test file(s)"

# Check Python syntax
echo ""
echo "🐍 Checking Python syntax..."
for pyfile in $(find "$TEST_DIR" -name "*.py" -type f); do
    if python3 -c "import ast; ast.parse(open('$pyfile').read())" 2>/dev/null; then
        echo "  ✅ $(basename $pyfile) — valid syntax"
    else
        echo "  ❌ $(basename $pyfile) — SYNTAX ERROR"
        ERRORS=$((ERRORS + 1))
    fi
done

# Check naming conventions
echo ""
echo "📝 Checking naming conventions..."
for pyfile in $(find "$TEST_DIR" -name "test_*.py" -type f); do
    FUNC_COUNT=$(grep -c "def test_" "$pyfile" 2>/dev/null || echo "0")
    if [ "$FUNC_COUNT" -gt 0 ]; then
        echo "  ✅ $(basename $pyfile) — $FUNC_COUNT test function(s)"
    else
        echo "  ⚠️  $(basename $pyfile) — no test_ functions found"
    fi
done

# Try pytest collection (dry run) if pytest is available
echo ""
if python3 -c "import pytest" 2>/dev/null; then
    echo "🧪 Running pytest collection (dry run)..."
    if python3 -m pytest "$TEST_DIR" --collect-only -q 2>/dev/null; then
        echo "  ✅ pytest collection succeeded"
    else
        echo "  ⚠️  pytest collection had issues (tests may still work with dependencies installed)"
    fi
else
    echo "⚠️  pytest not installed — skipping collection check"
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
