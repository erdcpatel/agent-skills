# 🧪 Step-by-Step Testing Guide

A hands-on guide to test every module and verify each Agent Skills feature.
Follow these steps in order — each module builds on the previous one.

---

## Prerequisites

Before starting, ensure:
- ✅ Python 3.11+ installed (`python3 --version`)
- ✅ `uv` installed for running scripts (`uv --version`) — or use `pip install polars`
- ✅ This workspace is open in your Antigravity-compatible editor
- ✅ The `.agents/skills/` directory is at the workspace root

```bash
# Quick check — you should see 7 skill folders
ls .agents/skills/
# Expected: csv-explorer  data-pipeline  fastapi-scaffold  hello-world  polars-analyzer  project-bootstrap  system-health
```

---

## Module 1: Hello World 🟢

**Feature tested**: Basic `SKILL.md` with frontmatter (`name` + `description`) and body instructions.

### Step 1: Inspect the skill

```bash
cat .agents/skills/hello-world/SKILL.md
```

**What to observe:**
- YAML frontmatter between `---` markers
- `name: hello-world` matches the folder name
- `description` tells Antigravity **when** to activate this skill
- Body contains step-by-step markdown instructions

### Step 2: Test skill activation

Ask Antigravity any of these prompts (one at a time):

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"Hey there, say hello!"` | ✅ Yes | Matches "hello" in description |
| `"Good morning!"` | ✅ Yes | Matches "good morning" in description |
| `"Test if skills are working"` | ✅ Yes | Matches "test if skills are working" |
| `"What's 2+2?"` | ❌ No | No relation to greetings |

### Step 3: Verify the response

The agent should:
1. Run `date` command to get current date/time
2. Respond with a greeting including the date
3. Include a fun fact about today

**✅ Module 1 Pass Criteria**: Agent greets you with the current date and a fun fact.

---

## Module 2: System Health 🟢

**Feature tested**: Shell commands in instructions, `compatibility` field, and **Gotchas** section.

### Step 1: Inspect the skill

```bash
cat .agents/skills/system-health/SKILL.md
```

**What to observe:**
- `compatibility: Designed for macOS` — tells agents about environment requirements
- Multiple shell commands in the instructions
- **Gotchas** section at the bottom — prevents common agent mistakes

### Step 2: Test skill activation

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"How's my system doing?"` | ✅ Yes | Matches "system status" intent |
| `"Check CPU and memory usage"` | ✅ Yes | Matches "resource usage" |
| `"My Mac feels slow, diagnose it"` | ✅ Yes | Matches "slow performance" |
| `"Write a Python function"` | ❌ No | Unrelated to system health |

### Step 3: Verify the response

The agent should:
1. Run system commands (`uptime`, `df -h`, `ps aux`, etc.)
2. Present results in a **markdown table** with status emojis (✅/⚠️/🔴)
3. List top processes by CPU/memory
4. Give recommendations if any metric is high

### Step 4: Verify Gotchas work

Check that the agent:
- ❌ Does NOT use `ps aux --sort` (that's Linux, not macOS)
- ✅ Uses `ps aux | sort -rk 3` instead (macOS compatible)
- ✅ Converts `vm_stat` pages to bytes correctly (× 4096)

**✅ Module 2 Pass Criteria**: Health table with correct macOS commands and status indicators.

---

## Module 3: CSV Explorer 🟡

**Feature tested**: `scripts/` directory, bundled Python scripts, progressive disclosure.

### Step 1: Inspect the skill structure

```bash
# See the skill has a scripts/ directory
ls -la .agents/skills/csv-explorer/
ls -la .agents/skills/csv-explorer/scripts/

# Check the PEP 723 inline metadata in the script
head -10 .agents/skills/csv-explorer/scripts/analyze.py
```

**What to observe:**
- `scripts/analyze.py` and `scripts/visualize.py` are bundled with the skill
- Scripts have `# /// script` PEP 723 inline dependency declarations
- Scripts have `--help`, structured JSON output, and meaningful exit codes

### Step 2: Test the scripts directly (manual verification)

```bash
# Test the analyze script directly
cd /Users/dhavalpatel/workspace/agent-skills
uv run .agents/skills/csv-explorer/scripts/analyze.py demo-data/sales.csv

# Test the visualize script
uv run .agents/skills/csv-explorer/scripts/visualize.py demo-data/sales.csv --column region --chart bar

# Test --help
uv run .agents/skills/csv-explorer/scripts/analyze.py --help
```

**Expected**: JSON output with file_info, columns, numeric_stats, categorical_stats, data_quality.

### Step 3: Test via Antigravity

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"Explore the demo-data/sales.csv file"` | ✅ Yes | Explicit CSV mention |
| `"What's in the sales data file?"` | ✅ Yes | Asks to understand data |
| `"Show me stats for demo-data/sales.csv"` | ✅ Yes | Wants summary statistics |
| `"Create a REST API"` | ❌ No | Different domain |

### Step 4: Verify the response

The agent should:
1. Run `head` to preview the file
2. Run `scripts/analyze.py` against the CSV
3. Present formatted results with:
   - Overview (rows, columns, size)
   - Column summary table
   - Key statistics for numeric columns
   - Data quality assessment

### Step 5: Test visualization (optional)

Ask: `"Show me a bar chart of sales by region from demo-data/sales.csv"`

The agent should run `scripts/visualize.py` and show an ASCII bar chart.

**✅ Module 3 Pass Criteria**: Agent runs bundled script, presents structured analysis.

---

## Module 4: FastAPI Scaffold 🟡

**Feature tested**: `assets/` directory with templates, multi-step **checklists**, validation script.

### Step 1: Inspect the skill structure

```bash
# See templates in assets/
ls .agents/skills/fastapi-scaffold/assets/
# Expected: main_template.py  model_template.py  requirements.txt  router_template.py

# See validation script
cat .agents/skills/fastapi-scaffold/scripts/validate_project.sh
```

**What to observe:**
- `assets/` contains template files the agent adapts
- SKILL.md has a **checklist** (`- [ ] Step 1: ...`) for tracking progress
- `scripts/validate_project.sh` validates the generated project

### Step 2: Test via Antigravity

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"Create a FastAPI app for a todo list"` | ✅ Yes | API creation request |
| `"Build me a REST API for managing books"` | ✅ Yes | REST service request |
| `"I need CRUD endpoints for a user management system"` | ✅ Yes | CRUD operations |
| `"Analyze my CSV file"` | ❌ No | Data analysis, not API creation |

### Step 3: Verify the response

Ask: `"Create a FastAPI app for a todo list API in the demo-apps/ folder"`

The agent should:
1. Parse requirements (Todo entity with fields)
2. Create project structure in `demo-apps/todo-api/`
3. Generate `main.py`, `models.py`, route files from templates
4. Run validation: `bash scripts/validate_project.sh demo-apps/todo-api`
5. Show file tree + run instructions + curl examples

### Step 4: Verify the generated project

```bash
# Check structure
ls -R demo-apps/todo-api/

# Validate manually
bash .agents/skills/fastapi-scaffold/scripts/validate_project.sh demo-apps/todo-api

# Try running it (optional)
cd demo-apps/todo-api && pip install -r requirements.txt && uvicorn app.main:app --reload
```

**✅ Module 4 Pass Criteria**: Valid FastAPI project generated with models, routes, and passing validation.

---

## Module 5: Polars Analyzer 🟠

**Feature tested**: `references/` directory (progressive disclosure), **validation loops**, structured output.

### Step 1: Inspect the skill structure

```bash
# See references/ directory
ls .agents/skills/polars-analyzer/references/
# Expected: output-schema.md  polars-cheatsheet.md

# See the validation loop in SKILL.md
grep -A 5 "validation" .agents/skills/polars-analyzer/SKILL.md
```

**What to observe:**
- `references/polars-cheatsheet.md` — loaded only when Polars operations needed
- `references/output-schema.md` — defines expected JSON output format
- SKILL.md describes a **validation loop**: analyze → validate → fix → re-validate
- Uses Polars by default (not Pandas) — "Provide defaults, not menus"

### Step 2: Test scripts directly

```bash
cd /Users/dhavalpatel/workspace/agent-skills

# Summary report
uv run .agents/skills/polars-analyzer/scripts/analyze.py demo-data/employees.csv --report summary

# Full report
uv run .agents/skills/polars-analyzer/scripts/analyze.py demo-data/employees.csv --report full

# Validate the output (pipe JSON through validator)
uv run .agents/skills/polars-analyzer/scripts/analyze.py demo-data/employees.csv --report full | \
  uv run .agents/skills/polars-analyzer/scripts/validate.py -

# Format as markdown report
uv run .agents/skills/polars-analyzer/scripts/analyze.py demo-data/employees.csv --report full | \
  uv run .agents/skills/polars-analyzer/scripts/format_report.py -
```

### Step 3: Test via Antigravity

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"Analyze demo-data/employees.csv and find salary trends"` | ✅ Yes | Data analysis request |
| `"Clean up the messy employee data and make a report"` | ✅ Yes | Data cleaning + report |
| `"Find outliers in the employee salaries"` | ✅ Yes | Statistical analysis |
| `"Create an API endpoint"` | ❌ No | API creation, not analysis |

### Step 4: Verify data quality detection

The employees.csv has **intentional issues** the agent should find:
- 🔍 **Missing emails** — rows 2, 5, 8, 12, 14, 17 have empty email fields
- 🔍 **Date format inconsistency** — row 9 uses `15/02/2016`, row 16 uses `06-2018-01`
- 🔍 **Salary outlier** — row 19 (Sam Hughes) has salary `999999`

### Step 5: Verify the validation loop

The agent should:
1. Run `analyze.py --report full`
2. Run `validate.py` on the output
3. If validation fails → fix → re-validate
4. Only proceed to `format_report.py` after validation passes

**✅ Module 5 Pass Criteria**: Agent detects messy data, validates output, generates clean report.

---

## Module 6: Data Pipeline 🟠

**Feature tested**: Multi-script composition, config-driven transforms, `--dry-run`, FastAPI serving.

### Step 1: Inspect the skill structure

```bash
# See all 4 pipeline scripts
ls .agents/skills/data-pipeline/scripts/
# Expected: ingest.py  serve.py  transform.py  validate.py

# See the config template
cat .agents/skills/data-pipeline/assets/config_template.yaml

# Check reference docs
cat .agents/skills/data-pipeline/references/pipeline-patterns.md
```

**What to observe:**
- 4 scripts form a pipeline: ingest → transform → validate → serve
- Config template drives transformations (YAML)
- All scripts support `--dry-run`
- `serve.py` creates a FastAPI app on the fly

### Step 2: Test the pipeline manually

```bash
cd /Users/dhavalpatel/workspace/agent-skills

# Step 2a: Ingest (dry run first)
uv run .agents/skills/data-pipeline/scripts/ingest.py demo-data/sales.csv --output /tmp/ingested.csv --dry-run

# Step 2b: Ingest (for real)
uv run .agents/skills/data-pipeline/scripts/ingest.py demo-data/sales.csv --output /tmp/ingested.csv

# Step 2c: Create a pipeline config
cat > /tmp/pipeline_config.yaml << 'EOF'
pipeline:
  name: "sales-pipeline"
  source: "/tmp/ingested.csv"
transforms:
  - type: drop_nulls
    columns: ["revenue"]
  - type: add_column
    name: "profit"
    expression: "revenue - cost"
  - type: sort
    by: "profit"
    descending: true
EOF

# Step 2d: Transform
uv run .agents/skills/data-pipeline/scripts/transform.py /tmp/ingested.csv \
  --config /tmp/pipeline_config.yaml --output /tmp/transformed.csv

# Step 2e: Validate
uv run .agents/skills/data-pipeline/scripts/validate.py /tmp/transformed.csv \
  --checks row_count,no_nulls,no_dupes

# Step 2f: Serve (Ctrl+C to stop)
uv run .agents/skills/data-pipeline/scripts/serve.py /tmp/transformed.csv --port 8000
# Then open http://localhost:8000/docs in your browser
```

### Step 3: Test via Antigravity

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"Build a data pipeline: load sales.csv, add a profit column, serve via API"` | ✅ Yes | Full ETL pipeline |
| `"Process demo-data/logs.json and create an API to query the logs"` | ✅ Yes | Data → API workflow |
| `"Create an ETL workflow for the sales data"` | ✅ Yes | ETL keywords |
| `"What time is it?"` | ❌ No | Unrelated |

### Step 4: Verify the end-to-end flow

The agent should:
1. Create a pipeline config YAML from the template
2. Run `ingest.py` to load the data
3. Run `transform.py` with the config to add computed columns
4. Run `validate.py` to check the output
5. Run `serve.py` to start the API
6. Tell you the API URL and show example requests

### Step 5: Test the API (after serve.py starts)

```bash
curl http://localhost:8000/          # API info
curl http://localhost:8000/data      # All records (paginated)
curl http://localhost:8000/data/0    # First record
curl http://localhost:8000/stats     # Summary statistics
curl http://localhost:8000/health    # Health check
```

**✅ Module 6 Pass Criteria**: Data flows from CSV → transform → API with a running FastAPI server.

---

## Module 7: Project Bootstrap 🔴

**Feature tested**: `evals/`, `allowed-tools`, `license`, `metadata`, and all frontmatter fields.

### Step 1: Inspect the skill

```bash
# See all frontmatter fields
head -15 .agents/skills/project-bootstrap/SKILL.md

# See the eval test cases
cat .agents/skills/project-bootstrap/evals/evals.json | python3 -m json.tool
```

**What to observe:**
- `license: Apache-2.0` — declares the skill's license
- `metadata:` with `author`, `version`, `category` — custom key-value pairs
- `allowed-tools: Bash(git:*) Bash(python3:*) Read` — pre-approved tools
- `evals/evals.json` — test cases with `should_trigger` and `assertions`

### Step 2: Test skill activation

| Prompt | Should Trigger? | Why? |
|--------|----------------|------|
| `"Bootstrap a new Python library called textutils"` | ✅ Yes | New project from scratch |
| `"Set up a new FastAPI project for user management"` | ✅ Yes | New project setup |
| `"Create a data pipeline project called sales-etl"` | ✅ Yes | New project init |
| `"Fix the bug on line 42"` | ❌ No | Fixing existing code |
| `"What's the best way to structure a Python project?"` | ❌ No | Conceptual question |

### Step 3: Test project generation

Ask: `"Bootstrap a new Python library called textutils in demo-apps/"`

The agent should:
1. Create `demo-apps/textutils/` with proper structure
2. Generate `pyproject.toml`, `README.md`, `.gitignore`
3. Create `src/textutils/__init__.py` and `tests/`
4. Initialize git repo
5. Validate the project

### Step 4: Verify the generated project

```bash
# Check structure
find demo-apps/textutils -type f | sort

# Verify pyproject.toml
cat demo-apps/textutils/pyproject.toml

# Verify tests can be collected
cd demo-apps/textutils && python -m pytest tests/ --co
```

### Step 5: Review eval test cases (for audience)

Walk through `evals/evals.json` and explain:
- **should_trigger: true** — prompts that SHOULD activate this skill
- **should_trigger: false** — prompts that should NOT (edge cases!)
- **assertions** — specific checks on the output quality

**✅ Module 7 Pass Criteria**: Complete project generated with all files, git init, and passing validation.

---

## 🏁 End-to-End Demo Flow

For a live audience presentation, walk through the modules in order:

```
1. "Hey there!" → Hello World (30 sec)
   → Show: SKILL.md is just markdown with frontmatter

2. "Check my system health" → System Health (1 min)  
   → Show: Gotchas prevent common mistakes

3. "Explore demo-data/sales.csv" → CSV Explorer (2 min)
   → Show: scripts/ directory, JSON output

4. "Create a FastAPI todo app" → FastAPI Scaffold (3 min)
   → Show: assets/ templates, checklist, validation

5. "Analyze demo-data/employees.csv, find issues" → Polars Analyzer (3 min)
   → Show: references/ loaded on demand, validation loop

6. "Pipeline: load sales.csv, add profit, serve via API" → Data Pipeline (4 min)
   → Show: 4 scripts orchestrated, config-driven, running API

7. "Bootstrap a Python library" → Project Bootstrap (3 min)
   → Show: evals, all frontmatter fields, production-ready
```

**Total demo time: ~16 minutes**

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `python3` is 3.9 | Use `uv run` instead — it respects PEP 723 `requires-python` |
| Script can't find polars | Run with `uv run scripts/analyze.py` (auto-installs deps) |
| Skill doesn't trigger | Check `description` field — does it match your prompt's intent? |
| Permission denied on `.sh` | Run `chmod +x .agents/skills/*/scripts/*.sh` |
| FastAPI port in use | Use `--port 9000` or kill the existing process |
