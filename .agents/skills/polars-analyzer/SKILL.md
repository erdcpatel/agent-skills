---
name: polars-analyzer
description: >
  Perform data analysis and transformation using Polars — clean messy data,
  compute aggregations, detect outliers, and generate formatted reports. Use
  when the user wants to analyze data, clean a dataset, compute statistics,
  find trends, or work with DataFrames. This skill uses Polars (not Pandas)
  for fast, memory-efficient data processing.
compatibility: Requires Python 3.11+ and uv (or pip with polars installed).
metadata:
  author: agent-skills-demo
  version: "1.0"
---

# Polars Data Analyzer

Analyze, clean, and report on datasets using the Polars DataFrame library.

## When to use

Use this skill when:
- The user wants in-depth data analysis beyond simple CSV exploration
- Data needs cleaning (nulls, duplicates, outliers, type issues)
- The user wants aggregations, group-by analysis, or trend detection
- A formatted report with findings and recommendations is needed

For quick CSV overviews, the `csv-explorer` skill may be more appropriate.

## Workflow

### 1. Understand the data

Read the file and run the analysis script to get an initial assessment:

```bash
python3 scripts/analyze.py <file_path> --report summary
```

### 2. Clean the data (if needed)

If data quality issues are detected, clean the data:

```bash
python3 scripts/analyze.py <file_path> --report clean --output cleaned_data.csv
```

### 3. Perform analysis

Run the detailed analysis:

```bash
python3 scripts/analyze.py <file_path> --report full
```

### 4. Validate results

Always validate the analysis output:

```bash
python3 scripts/validate.py <output_json>
```

If validation fails:
- Review the error message
- Fix the issues in the analysis
- Run validation again
- **Only proceed when validation passes**

### 5. Format the report

Generate a markdown report from the analysis results:

```bash
python3 scripts/format_report.py <output_json>
```

## Report Structure

Use the template in `assets/report_template.md`, adapting sections as needed:

```markdown
# Data Analysis Report: <dataset_name>

## Executive Summary
[One paragraph with key findings]

## Data Overview
[Rows, columns, types, quality assessment]

## Key Findings
[Numbered list of significant discoveries]

## Detailed Analysis
[Tables, statistics, and breakdowns]

## Recommendations
[Actionable next steps based on findings]
```

## Reference Material

For Polars-specific operations, consult:
- `references/polars-cheatsheet.md` — Common operations and syntax
- `references/output-schema.md` — Expected JSON output format

These are loaded only when needed. The cheatsheet is especially useful for
complex operations like window functions, joins, or time-series analysis.

## Gotchas

- **Use Polars, not Pandas.** This skill always uses Polars. If the user
  mentions Pandas, explain the performance benefits and use Polars anyway.
- Date parsing: Polars is strict about date formats. Use `pl.col("date").str.strptime()`
  with an explicit format string rather than relying on auto-detection.
- Large datasets: Polars is lazy by default when using `scan_csv()`. Prefer
  lazy evaluation for files over 100MB to avoid memory issues.
- Null handling: Polars distinguishes between `null` and `NaN`. Use
  `drop_nulls()` for missing values and `is_nan()` for float NaN.
