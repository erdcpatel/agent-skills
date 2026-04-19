# 🎓 Learn Agent Skills — Hands-On with Antigravity

> A progressive, demo-ready curriculum for mastering the [Agent Skills](https://agentskills.io) open format.

## What is Agent Skills?

**Agent Skills** is an open format for giving AI agents new capabilities and expertise. A skill is simply a folder containing a `SKILL.md` file with instructions that agents can discover, activate, and execute.

```
my-skill/
├── SKILL.md          # Required: metadata + instructions
├── scripts/          # Optional: executable code
├── references/       # Optional: documentation
└── assets/           # Optional: templates, resources
```

## How Skills Work

1. **Discovery** — At startup, the agent reads only the `name` and `description` from each skill
2. **Activation** — When a task matches a skill's description, the full `SKILL.md` is loaded
3. **Execution** — The agent follows the instructions, loading scripts/references as needed

## Curriculum Modules

| # | Module | Level | Feature Covered | Tech |
|---|--------|-------|-----------------|------|
| 1 | [Hello World](#module-1-hello-world) | 🟢 Beginner | SKILL.md basics | Shell |
| 2 | [System Health](#module-2-system-health) | 🟢 Beginner | Commands + Gotchas | Shell |
| 3 | [CSV Explorer](#module-3-csv-explorer) | 🟡 Intermediate | `scripts/` directory | Python |
| 4 | [FastAPI Scaffold](#module-4-fastapi-scaffold) | 🟡 Intermediate | `assets/` + checklists | FastAPI |
| 5 | [Polars Analyzer](#module-5-polars-analyzer) | 🟠 Advanced | `references/` + validation | Polars |
| 6 | [Data Pipeline](#module-6-data-pipeline) | 🟠 Advanced | Multi-script composition | All |
| 7 | [Project Bootstrap](#module-7-project-bootstrap) | 🔴 Expert | Evals + optimization | All |

## Tech Stack

- **Python 3.11+** — Scripts and analysis
- **Shell (zsh)** — System commands
- **FastAPI** — API scaffolding
- **Polars** — Data analysis (modern, fast DataFrame library)
- **Antigravity** — Agent client

## Quick Start

```bash
# Skills are located at:
.agents/skills/

# Demo data for exercises:
demo-data/

# Try it: ask Antigravity about any skill's domain!
```

## Guides

- 🧪 [**Step-by-Step Testing Guide**](docs/testing-guide.md) — Test every module with detailed steps, trigger tables, and pass criteria
- 📋 [**Cheatsheet**](docs/cheatsheet.md) — One-page quick reference for all Agent Skills concepts

## Specification Quick Reference

| Field | Required | Description |
|-------|----------|-------------|
| `name` | ✅ | Lowercase, hyphens only, matches folder name |
| `description` | ✅ | When to activate (1-1024 chars) |
| `license` | ❌ | License identifier |
| `compatibility` | ❌ | Environment requirements |
| `metadata` | ❌ | Custom key-value pairs |
| `allowed-tools` | ❌ | Pre-approved tools (experimental) |

## Resources

- 📖 [Agent Skills Specification](https://agentskills.io/specification)
- 🚀 [Quickstart Guide](https://agentskills.io/skill-creation/quickstart)
- 📝 [Best Practices](https://agentskills.io/skill-creation/best-practices)
- 🎯 [Optimizing Descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- 🧪 [Evaluating Skills](https://agentskills.io/skill-creation/evaluating-skills)
- 📦 [Example Skills (Anthropic)](https://github.com/anthropics/skills)
