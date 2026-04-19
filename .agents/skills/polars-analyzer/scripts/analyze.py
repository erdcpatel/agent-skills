# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0.0",
# ]
# ///
"""
Polars Data Analyzer — Analyze and clean datasets using Polars.

Usage:
    python analyze.py <file_path> --report <summary|clean|full> [--output FILE]

Options:
    --report TYPE    Report type: summary, clean, or full (default: summary)
    --output FILE    Write cleaned data to FILE (only for --report clean)
    --max-rows N     Max rows to process (default: -1 for all)
    --help           Show this help message

Output:
    JSON analysis report printed to stdout.

Exit codes:
    0 — Success
    1 — File not found
    2 — Invalid arguments
    3 — Analysis failed

Examples:
    python analyze.py data/employees.csv --report summary
    python analyze.py data/employees.csv --report clean --output cleaned.csv
    python analyze.py data/employees.csv --report full
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

import polars as pl


def summary_report(df: pl.DataFrame, file_path: str) -> dict:
    """Generate a summary report of the dataset."""
    path = Path(file_path)
    columns = []

    for col_name in df.columns:
        col = df[col_name]
        columns.append({
            "name": col_name,
            "dtype": str(col.dtype),
            "non_null": len(col) - col.null_count(),
            "null_count": col.null_count(),
            "null_pct": round(col.null_count() / len(col) * 100, 1) if len(col) > 0 else 0,
            "unique": col.n_unique(),
        })

    null_total = sum(c["null_count"] for c in columns)
    dup_count = len(df) - df.unique().shape[0]
    total_cells = len(df) * len(df.columns)
    quality_score = round(1 - (null_total + dup_count) / max(total_cells, 1), 2)

    issues = []
    for c in columns:
        if c["null_count"] > 0:
            issues.append(f"{c['null_count']} null values in '{c['name']}' column ({c['null_pct']}%)")
    if dup_count > 0:
        issues.append(f"{dup_count} duplicate rows detected")

    return {
        "report_type": "summary",
        "file": str(path),
        "overview": {
            "rows": len(df),
            "columns": len(df.columns),
            "file_size": _human_size(path.stat().st_size),
        },
        "columns": columns,
        "data_quality": {
            "score": quality_score,
            "issues": issues,
        },
    }


def clean_report(df: pl.DataFrame, file_path: str, output_path: Optional[str]) -> dict:
    """Clean dataset and report changes."""
    original_rows = len(df)
    changes = []

    # Remove exact duplicate rows
    df_clean = df.unique()
    dups_removed = original_rows - len(df_clean)
    if dups_removed > 0:
        changes.append(f"Removed {dups_removed} duplicate rows")

    # Detect and flag obvious date inconsistencies
    for col_name in df_clean.columns:
        col = df_clean[col_name]

        # Strip whitespace from string columns
        if col.dtype == pl.Utf8:
            df_clean = df_clean.with_columns(pl.col(col_name).str.strip_chars())
            changes.append(f"Stripped whitespace from '{col_name}'")

    if output_path:
        df_clean.write_csv(output_path)
        changes.append(f"Wrote cleaned data to {output_path}")

    result = summary_report(df_clean, file_path)
    result["report_type"] = "clean"
    result["cleaning"] = {
        "original_rows": original_rows,
        "cleaned_rows": len(df_clean),
        "changes": changes,
    }
    return result


def full_report(df: pl.DataFrame, file_path: str) -> dict:
    """Generate a comprehensive analysis report."""
    result = summary_report(df, file_path)
    result["report_type"] = "full"

    # Numeric analysis
    numeric_analysis = []
    numeric_cols = [c for c in df.columns if df[c].dtype in (pl.Float64, pl.Float32, pl.Int64, pl.Int32, pl.Int16, pl.Int8)]

    for col_name in numeric_cols:
        col = df[col_name].drop_nulls()
        if len(col) == 0:
            continue

        mean = float(col.mean())
        std = float(col.std()) if len(col) > 1 else 0
        q1 = float(col.quantile(0.25))
        q3 = float(col.quantile(0.75))

        outliers = 0
        if std > 0:
            lower = mean - 3 * std
            upper = mean + 3 * std
            outliers = col.filter((col < lower) | (col > upper)).len()

        numeric_analysis.append({
            "column": col_name,
            "min": float(col.min()),
            "max": float(col.max()),
            "mean": round(mean, 2),
            "median": round(float(col.median()), 2),
            "std": round(std, 2),
            "q1": round(q1, 2),
            "q3": round(q3, 2),
            "outliers": outliers,
        })

    result["numeric_analysis"] = numeric_analysis

    # Categorical analysis
    categorical_analysis = []
    cat_cols = [c for c in df.columns if df[c].dtype == pl.Utf8]

    for col_name in cat_cols:
        col = df[col_name].drop_nulls()
        if len(col) == 0:
            continue

        vc = col.value_counts().sort("count", descending=True)
        distribution = {row[col_name]: row["count"] for row in vc.head(10).to_dicts()}

        categorical_analysis.append({
            "column": col_name,
            "unique_count": col.n_unique(),
            "mode": vc[col_name][0] if len(vc) > 0 else None,
            "distribution": distribution,
        })

    result["categorical_analysis"] = categorical_analysis

    # Generate findings
    findings = []
    for stat in numeric_analysis:
        if stat["outliers"] > 0:
            findings.append(f"Column '{stat['column']}' has {stat['outliers']} potential outlier(s)")

    for cat in categorical_analysis:
        if cat["mode"]:
            findings.append(f"Most common '{cat['column']}' value: '{cat['mode']}'")

    if not findings:
        findings.append("No significant anomalies detected in the dataset")

    result["findings"] = findings

    # Generate recommendations
    recommendations = []
    for issue in result["data_quality"]["issues"]:
        if "null" in issue:
            recommendations.append(f"Investigate and fill: {issue}")
        elif "duplicate" in issue:
            recommendations.append(f"Review and remove: {issue}")

    for stat in numeric_analysis:
        if stat["outliers"] > 0:
            recommendations.append(
                f"Review outliers in '{stat['column']}' (range: {stat['min']} - {stat['max']})"
            )

    if not recommendations:
        recommendations.append("Dataset appears clean — no immediate action needed")

    result["recommendations"] = recommendations

    return result


def _human_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def main():
    parser = argparse.ArgumentParser(
        description="Analyze datasets using Polars. Outputs JSON analysis reports."
    )
    parser.add_argument("file_path", help="Path to the data file (CSV, TSV)")
    parser.add_argument(
        "--report", choices=["summary", "clean", "full"], default="summary",
        help="Report type (default: summary)"
    )
    parser.add_argument("--output", help="Output path for cleaned data (only with --report clean)")
    parser.add_argument("--max-rows", type=int, default=-1, help="Max rows to process (default: all)")

    args = parser.parse_args()

    path = Path(args.file_path)
    if not path.exists():
        print(f"Error: File not found: {args.file_path}", file=sys.stderr)
        sys.exit(1)

    if args.output and args.report != "clean":
        print("Error: --output is only valid with --report clean", file=sys.stderr)
        sys.exit(2)

    try:
        df = pl.read_csv(
            args.file_path,
            infer_schema_length=1000,
            ignore_errors=True,
            n_rows=args.max_rows if args.max_rows > 0 else None,
        )
    except Exception as e:
        print(f"Error: Failed to read file: {e}", file=sys.stderr)
        sys.exit(3)

    if args.report == "summary":
        result = summary_report(df, args.file_path)
    elif args.report == "clean":
        result = clean_report(df, args.file_path, args.output)
    elif args.report == "full":
        result = full_report(df, args.file_path)

    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
