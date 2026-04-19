# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Format analysis JSON into a readable markdown report.

Usage:
    python format_report.py <json_file> [--output report.md]

Options:
    --output FILE   Write report to file (default: stdout)
    --help          Show this help message

Examples:
    python format_report.py analysis.json
    python format_report.py analysis.json --output report.md
"""

import argparse
import json
import sys
from pathlib import Path


def format_report(data: dict) -> str:
    """Convert analysis JSON into markdown report."""
    lines = []
    file_name = Path(data.get("file", "dataset")).name

    lines.append(f"# 📊 Data Analysis Report: {file_name}")
    lines.append("")

    # Executive Summary
    ov = data.get("overview", {})
    dq = data.get("data_quality", {})
    quality_emoji = "✅" if dq.get("score", 0) >= 0.9 else "⚠️" if dq.get("score", 0) >= 0.7 else "🔴"

    lines.append("## Executive Summary")
    lines.append("")
    lines.append(
        f"Dataset contains **{ov.get('rows', 'N/A')} rows** and "
        f"**{ov.get('columns', 'N/A')} columns** "
        f"({ov.get('file_size', 'unknown size')}). "
        f"Data quality score: {quality_emoji} **{dq.get('score', 'N/A')}**"
    )
    lines.append("")

    # Data Overview
    lines.append("## Data Overview")
    lines.append("")
    lines.append("| Column | Type | Non-Null | Null % | Unique |")
    lines.append("|--------|------|----------|--------|--------|")
    for col in data.get("columns", []):
        lines.append(
            f"| {col['name']} | {col['dtype']} | {col['non_null']} | "
            f"{col['null_pct']}% | {col['unique']} |"
        )
    lines.append("")

    # Data Quality
    issues = dq.get("issues", [])
    if issues:
        lines.append("## Data Quality Issues")
        lines.append("")
        for issue in issues:
            lines.append(f"- ⚠️ {issue}")
        lines.append("")

    # Numeric Analysis
    numeric = data.get("numeric_analysis", [])
    if numeric:
        lines.append("## Numeric Statistics")
        lines.append("")
        lines.append("| Column | Min | Max | Mean | Median | Std Dev | Outliers |")
        lines.append("|--------|-----|-----|------|--------|---------|----------|")
        for stat in numeric:
            outlier_flag = f"⚠️ {stat.get('outliers', 0)}" if stat.get('outliers', 0) > 0 else "0"
            lines.append(
                f"| {stat['column']} | {stat['min']:,.2f} | {stat['max']:,.2f} | "
                f"{stat['mean']:,.2f} | {stat['median']:,.2f} | {stat['std']:,.2f} | {outlier_flag} |"
            )
        lines.append("")

    # Categorical Analysis
    categorical = data.get("categorical_analysis", [])
    if categorical:
        lines.append("## Categorical Distributions")
        lines.append("")
        for cat in categorical:
            lines.append(f"### {cat['column']} ({cat['unique_count']} unique values)")
            lines.append("")
            for value, count in list(cat.get("distribution", {}).items())[:5]:
                lines.append(f"- **{value}**: {count}")
            lines.append("")

    # Findings
    findings = data.get("findings", [])
    if findings:
        lines.append("## Key Findings")
        lines.append("")
        for i, finding in enumerate(findings, 1):
            lines.append(f"{i}. {finding}")
        lines.append("")

    # Recommendations
    recs = data.get("recommendations", [])
    if recs:
        lines.append("## Recommendations")
        lines.append("")
        for rec in recs:
            lines.append(f"- 💡 {rec}")
        lines.append("")

    # Cleaning info (if present)
    cleaning = data.get("cleaning")
    if cleaning:
        lines.append("## Cleaning Summary")
        lines.append("")
        lines.append(f"- Original rows: {cleaning['original_rows']}")
        lines.append(f"- Cleaned rows: {cleaning['cleaned_rows']}")
        for change in cleaning.get("changes", []):
            lines.append(f"- ✅ {change}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Format analysis JSON as markdown report.")
    parser.add_argument("json_file", help="Path to analysis JSON file (or - for stdin)")
    parser.add_argument("--output", help="Write report to file (default: stdout)")

    args = parser.parse_args()

    if args.json_file == "-":
        raw = sys.stdin.read()
    else:
        path = Path(args.json_file)
        if not path.exists():
            print(f"Error: File not found: {args.json_file}", file=sys.stderr)
            sys.exit(1)
        raw = path.read_text()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}", file=sys.stderr)
        sys.exit(2)

    report = format_report(data)

    if args.output:
        Path(args.output).write_text(report)
        print(f"Report written to {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()
