#!/bin/bash
# summarize.sh — Summarize a Git repository's current state
#
# Usage: bash summarize.sh [repo_path]
#
# Output:
#   Structured text summary with sections for repo info, recent commits,
#   branches, uncommitted changes, and contributor stats.
#
# Exit codes:
#   0 — Success
#   1 — Not a git repository

set -euo pipefail

REPO_PATH="${1:-.}"

# Verify git repo
if ! git -C "$REPO_PATH" rev-parse --is-inside-work-tree &>/dev/null; then
    echo "Error: '$REPO_PATH' is not a Git repository" >&2
    exit 1
fi

cd "$REPO_PATH"

echo "=== REPO_INFO ==="
REPO_NAME=$(basename "$(git rev-parse --show-toplevel)")
CURRENT_BRANCH=$(git branch --show-current 2>/dev/null || echo "DETACHED HEAD")
REMOTE_URL=$(git remote get-url origin 2>/dev/null || echo "no remote")
TOTAL_COMMITS=$(git rev-list --count HEAD 2>/dev/null || echo "0")
FIRST_COMMIT_DATE=$(git log --reverse --format="%ai" 2>/dev/null | head -1 || echo "unknown")
LAST_COMMIT_DATE=$(git log -1 --format="%ar" 2>/dev/null || echo "unknown")
IS_SHALLOW=$(git rev-parse --is-shallow-repository 2>/dev/null || echo "false")

echo "name: $REPO_NAME"
echo "branch: $CURRENT_BRANCH"
echo "remote: $REMOTE_URL"
echo "total_commits: $TOTAL_COMMITS"
echo "first_commit: $FIRST_COMMIT_DATE"
echo "last_commit: $LAST_COMMIT_DATE"
echo "shallow: $IS_SHALLOW"

echo ""
echo "=== RECENT_COMMITS ==="
git log --oneline --format="%h|%ar|%an|%s" -n 10 2>/dev/null || echo "No commits yet"

echo ""
echo "=== BRANCHES ==="
git branch -vv --no-color 2>/dev/null || echo "No branches"

echo ""
echo "=== UNCOMMITTED_CHANGES ==="
# Staged files
STAGED=$(git diff --cached --name-status 2>/dev/null | wc -l | tr -d ' ')
MODIFIED=$(git diff --name-status 2>/dev/null | wc -l | tr -d ' ')
UNTRACKED=$(git ls-files --others --exclude-standard 2>/dev/null | wc -l | tr -d ' ')

echo "staged: $STAGED"
echo "modified: $MODIFIED"
echo "untracked: $UNTRACKED"

if [ "$STAGED" -gt 0 ]; then
    echo "--- staged files ---"
    git diff --cached --name-status 2>/dev/null
fi

if [ "$MODIFIED" -gt 0 ]; then
    echo "--- modified files ---"
    git diff --name-status 2>/dev/null
fi

if [ "$UNTRACKED" -gt 0 ]; then
    echo "--- untracked files ---"
    git ls-files --others --exclude-standard 2>/dev/null | head -20
    REMAINING=$((UNTRACKED - 20))
    if [ "$REMAINING" -gt 0 ]; then
        echo "... and $REMAINING more"
    fi
fi

echo ""
echo "=== CONTRIBUTORS ==="
git shortlog -sne --no-merges HEAD 2>/dev/null | head -10 || echo "No contributors found"

echo ""
echo "=== TAGS ==="
git tag --sort=-creatordate 2>/dev/null | head -5 || echo "No tags"
