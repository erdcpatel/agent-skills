# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0.0",
# ]
# ///
"""
Data Validator — Validate a CSV file against specified checks.

Usage:
    python validate.py <csv_file> --checks <check1,check2,...>

Available checks:
    row_count   — Verify the file has at least 1 row
    no_nulls    — Verify no null values in any column
    schema      — Verify all columns have consistent types
    no_dupes    — Verify no duplicate rows

Options:
    --checks LIST   Comma-separated list of checks to run
    --min-rows N    Minimum expected rows (for row_count check, default: 1)
    --help          Show this help message

Exit codes:
    0 — All checks passed
    1 — File not found
    2 — Invalid arguments
    3 — Validation failed

Examples:
    python validate.py data.csv --checks row_count,no_nulls
    python validate.py data.csv --checks row_count,schema --min-rows 100
"""

import argparse
import json
import sys
from pathlib import Path

import polars as pl


def validate(df: pl.DataFrame, checks: list[str], min_rows: int = 1) -> dict:
    """Run validation checks on a DataFrame."""
    results = []
    all_passed = True

    for check in checks:
        match check:
            case "row_count":
                passed = len(df) >= min_rows
                results.append({
                    "check": "row_count",
                    "passed": passed,
                    "detail": f"{len(df)} rows (minimum: {min_rows})",
                })
                if not passed:
                    all_passed = False

            case "no_nulls":
                null_cols = []
                for col in df.columns:
                    n = df[col].null_count()
                    if n > 0:
                        null_cols.append({"column": col, "null_count": n})
                passed = len(null_cols) == 0
                results.append({
                    "check": "no_nulls",
                    "passed": passed,
                    "detail": "No nulls found" if passed else f"Nulls in: {null_cols}",
                })
                if not passed:
                    all_passed = False

            case "schema":
                inconsistencies = []
                for col in df.columns:
                    dtype = str(df[col].dtype)
                    if dtype == "Object":
                        inconsistencies.append(f"Column '{col}' has mixed types (Object)")
                passed = len(inconsistencies) == 0
                results.append({
                    "check": "schema",
                    "passed": passed,
                    "detail": "All columns have consistent types" if passed else "; ".join(inconsistencies),
                })
                if not passed:
                    all_passed = False

            case "no_dupes":
                dup_count = len(df) - df.unique().shape[0]
                passed = dup_count == 0
                results.append({
                    "check": "no_dupes",
                    "passed": passed,
                    "detail": f"No duplicates" if passed else f"{dup_count} duplicate rows found",
                })
                if not passed:
                    all_passed = False

            case _:
                results.append({
                    "check": check,
                    "passed": False,
                    "detail": f"Unknown check: '{check}'. Available: row_count, no_nulls, schema, no_dupes",
                })
                all_passed = False

    return {
        "valid": all_passed,
        "checks_run": len(results),
        "checks_passed": sum(1 for r in results if r["passed"]),
        "results": results,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate a CSV file.")
    parser.add_argument("csv_file", help="Path to CSV file")
    parser.add_argument("--checks", required=True, help="Comma-separated list of checks")
    parser.add_argument("--min-rows", type=int, default=1, help="Min expected rows (default: 1)")

    args = parser.parse_args()

    if not Path(args.csv_file).exists():
        print(f"Error: File not found: {args.csv_file}", file=sys.stderr)
        sys.exit(1)

    checks = [c.strip() for c in args.checks.split(",")]

    try:
        df = pl.read_csv(args.csv_file, infer_schema_length=1000, ignore_errors=True)
    except Exception as e:
        print(f"Error: Failed to read file: {e}", file=sys.stderr)
        sys.exit(1)

    result = validate(df, checks, args.min_rows)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["valid"] else 3)


if __name__ == "__main__":
    main()
