# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0.0",
#     "pyyaml>=6.0",
# ]
# ///
"""
Data Transformer — Apply Polars transformations based on a YAML config.

Usage:
    python transform.py <input_csv> --config <config.yaml> --output <output_csv> [--dry-run]

Options:
    --config FILE   YAML configuration file with transform steps
    --output FILE   Output CSV file path
    --dry-run       Preview transforms without writing
    --help          Show this help message

Supported transforms:
    drop_nulls   — Remove rows with nulls in specified columns
    rename       — Rename columns
    filter       — Filter rows by condition
    add_column   — Add a computed column
    sort         — Sort by columns

Exit codes:
    0 — Success
    1 — File not found
    2 — Config error
    3 — Transform error

Examples:
    python transform.py data.csv --config pipeline.yaml --output transformed.csv
    python transform.py data.csv --config pipeline.yaml --output - --dry-run
"""

import argparse
import json
import sys
from pathlib import Path

import polars as pl
import yaml


def apply_transforms(df: pl.DataFrame, transforms: list[dict], dry_run: bool = False) -> tuple[pl.DataFrame, list[str]]:
    """Apply a list of transform operations to a DataFrame."""
    log = []

    for i, transform in enumerate(transforms, 1):
        t_type = transform.get("type")
        before_rows = len(df)

        match t_type:
            case "drop_nulls":
                cols = transform.get("columns", df.columns)
                df = df.drop_nulls(subset=cols)
                dropped = before_rows - len(df)
                log.append(f"Step {i}: drop_nulls on {cols} — removed {dropped} rows")

            case "rename":
                mapping = transform.get("mapping", {})
                df = df.rename(mapping)
                log.append(f"Step {i}: rename — {mapping}")

            case "filter":
                column = transform["column"]
                op = transform["operator"]
                value = transform["value"]
                match op:
                    case "==" | "eq":
                        df = df.filter(pl.col(column) == value)
                    case "!=" | "ne":
                        df = df.filter(pl.col(column) != value)
                    case ">" | "gt":
                        df = df.filter(pl.col(column) > value)
                    case ">=" | "gte":
                        df = df.filter(pl.col(column) >= value)
                    case "<" | "lt":
                        df = df.filter(pl.col(column) < value)
                    case "<=" | "lte":
                        df = df.filter(pl.col(column) <= value)
                    case "contains":
                        df = df.filter(pl.col(column).str.contains(str(value)))
                    case _:
                        log.append(f"Step {i}: SKIPPED — unknown operator '{op}'")
                        continue
                filtered = before_rows - len(df)
                log.append(f"Step {i}: filter {column} {op} {value} — removed {filtered} rows")

            case "add_column":
                name = transform["name"]
                expr = transform["expression"]
                # Simple expression evaluation for common patterns
                # Supports: col_a + col_b, col_a - col_b, col_a * col_b, col_a / col_b
                parts = expr.split()
                if len(parts) == 3:
                    col_a, op, col_b = parts
                    match op:
                        case "+":
                            df = df.with_columns((pl.col(col_a) + pl.col(col_b)).alias(name))
                        case "-":
                            df = df.with_columns((pl.col(col_a) - pl.col(col_b)).alias(name))
                        case "*":
                            df = df.with_columns((pl.col(col_a) * pl.col(col_b)).alias(name))
                        case "/":
                            df = df.with_columns((pl.col(col_a) / pl.col(col_b)).alias(name))
                log.append(f"Step {i}: add_column '{name}' = {expr}")

            case "sort":
                by = transform.get("by")
                if isinstance(by, str):
                    by = [by]
                descending = transform.get("descending", False)
                if isinstance(descending, bool):
                    descending = [descending] * len(by)
                df = df.sort(by, descending=descending)
                log.append(f"Step {i}: sort by {by} (descending={descending})")

            case _:
                log.append(f"Step {i}: SKIPPED — unknown transform type '{t_type}'")

    return df, log


def main():
    parser = argparse.ArgumentParser(description="Apply Polars transforms from YAML config.")
    parser.add_argument("input_csv", help="Input CSV file")
    parser.add_argument("--config", required=True, help="YAML config file")
    parser.add_argument("--output", required=True, help="Output CSV file")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")

    args = parser.parse_args()

    # Validate inputs
    if not Path(args.input_csv).exists():
        print(f"Error: Input file not found: {args.input_csv}", file=sys.stderr)
        sys.exit(1)

    if not Path(args.config).exists():
        print(f"Error: Config file not found: {args.config}", file=sys.stderr)
        sys.exit(1)

    # Load config
    try:
        with open(args.config) as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"Error: Failed to parse config: {e}", file=sys.stderr)
        sys.exit(2)

    transforms = config.get("transforms", [])
    if not transforms:
        print("Error: No transforms defined in config", file=sys.stderr)
        sys.exit(2)

    # Load data
    try:
        df = pl.read_csv(args.input_csv, infer_schema_length=1000, ignore_errors=True)
    except Exception as e:
        print(f"Error: Failed to read {args.input_csv}: {e}", file=sys.stderr)
        sys.exit(3)

    before_rows = len(df)
    before_cols = len(df.columns)

    # Apply transforms
    df_transformed, log = apply_transforms(df, transforms, args.dry_run)

    result = {
        "input": args.input_csv,
        "output": args.output,
        "dry_run": args.dry_run,
        "before": {"rows": before_rows, "columns": before_cols},
        "after": {"rows": len(df_transformed), "columns": len(df_transformed.columns)},
        "transforms_applied": len(log),
        "log": log,
    }

    if not args.dry_run:
        df_transformed.write_csv(args.output)
        result["action"] = f"Wrote {len(df_transformed)} rows to {args.output}"
    else:
        result["action"] = "DRY RUN — no files written"

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
