---
name: csv-explorer
description: >
  Explore and analyze CSV files — compute summary statistics, show distributions,
  find patterns, and generate text-based visualizations. Use when the user has a
  CSV file and wants to understand its contents, get quick stats, or explore the
  data, even if they don't explicitly say "CSV" or "analyze."
compatibility: Requires Python 3.11+ and uv (or pip).
---

# CSV Data Explorer

Quickly explore any CSV file to understand its structure, content, and patterns.

## When to use

Use this skill when:
- The user asks to "look at" or "explore" a CSV file
- The user wants summary statistics or a data overview
- The user provides a CSV path and asks what's in it
- The user wants to understand data quality (nulls, duplicates, outliers)

## Steps

### Step 1: Understand the file

Before running any analysis, read the first few lines to understand the structure:

```bash
head -5 <file_path>
wc -l <file_path>
```

### Step 2: Run the analysis script

Run the bundled analysis script against the CSV file:

```bash
python3 scripts/analyze.py <file_path>
```

The script outputs JSON with:
- Column names, types, and null counts
- Numeric column statistics (min, max, mean, median, std)
- Categorical column value counts
- Row count and duplicate detection

### Step 3: Generate a visualization (optional)

If the user wants charts or visual summaries:

```bash
python3 scripts/visualize.py <file_path> --column <column_name> --chart <bar|hist|top>
```

### Step 4: Present results

Format the JSON output into a readable markdown summary with:
1. **Overview** — rows, columns, file size
2. **Column Summary** — table of all columns with types and null %
3. **Key Statistics** — notable findings from the analysis
4. **Data Quality** — issues found (nulls, duplicates, outliers)

## Output Format

```markdown
## 📊 Data Explorer Report: <filename>

### Overview
- **Rows**: N | **Columns**: M | **Size**: X KB

### Column Summary
| Column | Type | Non-Null | Unique | Sample Values |
|--------|------|----------|--------|---------------|
| ...    | ...  | ...      | ...    | ...           |

### Key Statistics
<numeric stats table>

### Data Quality Issues
- ⚠️ N null values in column X
- ⚠️ N duplicate rows detected
```

## Gotchas

- Always try to detect the CSV delimiter — it might be `;`, `\t`, or `|`,
  not just `,`. The analysis script handles this automatically.
- Large files (>100MB) should be sampled first. The script defaults to
  analyzing the first 10,000 rows for performance.
- Date columns might not be auto-detected. Look for columns with names
  like "date", "time", "created", "updated" and note them in the report.
