---
name: git-summary
description: >
  Summarize a Git repository's current state — recent commits, branch info,
  uncommitted changes, and contributor activity. Use when the user asks
  "what changed", "show recent commits", "summarize this repo", "git status",
  or wants an overview of repository activity.
compatibility: Requires git and shell access.
metadata:
  author: agent-skills-demo
  version: "1.0"
---

# Git Summary

Generate a quick, readable summary of a Git repository's state.

## When to Use

Use this skill when:
- The user asks "what changed?" or "show me the repo status"
- The user wants to see recent commits or branch info
- The user asks about contributors or activity
- The user wants a quick overview before starting work

## Steps

### Step 1: Verify it's a git repo

```bash
git rev-parse --is-inside-work-tree 2>/dev/null
```

If this fails, inform the user the current directory is not a Git repository.

### Step 2: Run the summary script

```bash
bash scripts/summarize.sh [repo_path]
```

If no path is provided, the script uses the current directory.

The script outputs sections for:
- Repository info (name, current branch, remote URL)
- Recent commits (last 10)
- Branch overview (local and tracking status)
- Uncommitted changes (staged, modified, untracked)
- Contributor stats (top committers)

### Step 3: Present results

Format the output as a clean markdown report:

```markdown
## 🔍 Git Repository Summary: <repo_name>

### Current State
- **Branch**: main
- **Last commit**: 2h ago — "feat: add todo API" by Alice

### Recent Activity
| Hash | Date | Author | Message |
|------|------|--------|---------|

### Uncommitted Changes
- 2 modified files
- 1 untracked file

### Contributors
| Author | Commits | Last Active |
|--------|---------|-------------|
```

## Gotchas

- The script must be run from within a git repository (or given a path to one)
- Shallow clones may not show full history — note this in the report
- Large repos with 1000+ commits: the script limits to the last 50 for performance
- Detached HEAD state should be detected and reported clearly
