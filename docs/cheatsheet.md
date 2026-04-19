# 📋 Agent Skills Cheatsheet

Quick reference for creating and using Agent Skills with Antigravity.

---

## Skill Structure

```
my-skill/
├── SKILL.md          # Required: metadata + instructions
├── scripts/          # Optional: executable code
├── references/       # Optional: documentation loaded on demand
└── assets/           # Optional: templates, resources
```

**Location**: Place skills in `.agents/skills/` at the workspace root.

---

## SKILL.md Frontmatter

```yaml
---
name: my-skill               # Required: lowercase, hyphens, matches folder
description: >               # Required: when to activate (1-1024 chars)
  Do X when the user asks
  about Y or Z.
compatibility: macOS + Python # Optional: environment requirements
license: Apache-2.0          # Optional: license identifier
metadata:                     # Optional: custom key-value pairs
  author: your-name
  version: "1.0"
allowed-tools: Bash(git:*)   # Optional: pre-approved tools (experimental)
---

# Instructions go here in Markdown

## When to use
...

## Steps
1. ...
2. ...
```

---

## How Skills Work (3 Phases)

| Phase | What Happens | Token Cost |
|-------|-------------|------------|
| 🔍 **Discovery** | Agent reads `name` + `description` only | ~100 tokens |
| ⚡ **Activation** | Full `SKILL.md` body loaded into context | <5000 tokens |
| 🏃 **Execution** | Agent follows instructions, loads files as needed | Variable |

---

## Best Practices Cheat Codes

| Pattern | When to Use | Example |
|---------|-------------|---------|
| **Gotchas section** | Platform-specific quirks | `vm_stat` uses pages not bytes |
| **Checklists** | Multi-step workflows | `- [ ] Step 1: ...` |
| **Validation loops** | Quality-critical output | Run → validate → fix → re-validate |
| **Plan-validate-execute** | Destructive operations | Analyze → validate → fill → verify |
| **Output templates** | Consistent formatting | Report template in `assets/` |
| **Progressive disclosure** | Large skills | SKILL.md → references/ → scripts/ |
| **Defaults, not menus** | Tool selection | "Use Polars" not "Choose Polars or Pandas" |

---

## Description Writing Tips

✅ **Do**:
- Use imperative: "Use this skill when..."
- Focus on user intent, not implementation
- Include keywords users might say
- Be specific about what triggers activation

❌ **Don't**:
- Be too vague: "Helps with data"
- Be too verbose: explain the entire skill
- Overlap with other skills' domains

---

## Script Design for Agents

```python
# ✅ Good agent-friendly script
# 1. --help flag with usage examples
# 2. Structured JSON output
# 3. Meaningful exit codes
# 4. Clear error messages
# 5. No interactive prompts
# 6. --dry-run support
```

| Principle | Why |
|-----------|-----|
| Non-interactive | Agents can't respond to prompts |
| `--help` | Agent reads it to understand usage |
| JSON output | Easy for agent to parse |
| Distinct exit codes | Agent knows what went wrong |
| `--dry-run` | Preview before destructive ops |
| Idempotent | Safe to retry on failure |

---

## This Repo's Skills

| Skill | Level | Features Demonstrated |
|-------|-------|-----------------------|
| `hello-world` | 🟢 | Bare minimum SKILL.md |
| `system-health` | 🟢 | Shell commands, gotchas, compatibility |
| `csv-explorer` | 🟡 | scripts/, PEP 723 deps, JSON output |
| `fastapi-scaffold` | 🟡 | assets/, checklists, validation script |
| `polars-analyzer` | 🟠 | references/, validation loops, report templates |
| `data-pipeline` | 🟠 | Multi-script, config-driven, dry-run, serve |
| `project-bootstrap` | 🔴 | Evals, allowed-tools, license, metadata |

---

## Quick Commands

```bash
# Test a skill — just ask Antigravity!
"Hey, say hello!"                    → hello-world
"Check my system health"             → system-health
"Explore demo-data/sales.csv"        → csv-explorer
"Create a FastAPI app for todos"     → fastapi-scaffold
"Analyze demo-data/employees.csv"    → polars-analyzer
"Build a pipeline for sales data"    → data-pipeline
"Bootstrap a new Python project"     → project-bootstrap
```

---

## Resources

- 📖 [agentskills.io](https://agentskills.io) — Official specification
- 📦 [github/anthropics/skills](https://github.com/anthropics/skills) — Example skills
- 💬 [Discord](https://discord.gg/MKPE9g8aUy) — Community
