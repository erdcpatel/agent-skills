# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0.0",
# ]
# ///
"""
CSV Analyzer — Explore any CSV file and output structured statistics as JSON.

Usage:
    python analyze.py <csv_file> [--max-rows N] [--delimiter CHAR]

Options:
    --max-rows N      Maximum rows to analyze (default: 10000, use -1 for all)
    --delimiter CHAR  CSV delimiter (default: auto-detect)
    --help            Show this help message

Output:
    JSON object with file_info, columns, numeric_stats, categorical_stats,
    and data_quality sections.

Examples:
    python analyze.py data/sales.csv
    python analyze.py data/large_file.csv --max-rows 5000
    python analyze.py data/tsv_file.tsv --delimiter $'\\t'
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

import polars as pl


def detect_delimiter(file_path: str) -> str:
    """Auto-detect CSV delimiter by checking first line."""
    with open(file_path, "r") as f:
        first_line = f.readline()

    delimiters = [",", ";", "\t", "|"]
    counts = {d: first_line.count(d) for d in delimiters}
    return max(counts, key=counts.get)


def analyze_csv(file_path: str, max_rows: int = 10000, delimiter: Optional[str] = None) -> dict:
    """Analyze a CSV file and return structured statistics."""
    path = Path(file_path)

    if not path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    if not path.suffix.lower() in (".csv", ".tsv", ".txt"):
        print(f"Error: Expected a CSV/TSV file, got: {path.suffix}", file=sys.stderr)
        sys.exit(2)

    # Detect delimiter
    sep = delimiter or detect_delimiter(file_path)

    # Read the file
    try:
        df = pl.read_csv(
            file_path,
            separator=sep,
            n_rows=max_rows if max_rows > 0 else None,
            infer_schema_length=1000,
            ignore_errors=True,
        )
    except Exception as e:
        print(f"Error: Failed to read CSV: {e}", file=sys.stderr)
        sys.exit(3)

    file_size = path.stat().st_size
    total_lines = sum(1 for _ in open(file_path)) - 1  # subtract header

    # File info
    result = {
        "file_info": {
            "path": str(path.absolute()),
            "name": path.name,
            "size_bytes": file_size,
            "size_human": _human_size(file_size),
            "total_rows": total_lines,
            "analyzed_rows": len(df),
            "columns": len(df.columns),
            "delimiter": sep,
        },
        "columns": [],
        "numeric_stats": [],
        "categorical_stats": [],
        "data_quality": {
            "null_counts": {},
            "duplicate_rows": 0,
            "issues": [],
        },
    }

    # Column info
    for col_name in df.columns:
        col = df[col_name]
        null_count = col.null_count()
        unique_count = col.n_unique()

        col_info = {
            "name": col_name,
            "dtype": str(col.dtype),
            "non_null": len(col) - null_count,
            "null_count": null_count,
            "null_pct": round(null_count / len(col) * 100, 1) if len(col) > 0 else 0,
            "unique": unique_count,
            "sample_values": [str(v) for v in col.drop_nulls().head(3).to_list()],
        }
        result["columns"].append(col_info)

        if null_count > 0:
            result["data_quality"]["null_counts"][col_name] = null_count
            result["data_quality"]["issues"].append(
                f"Column '{col_name}' has {null_count} null values ({col_info['null_pct']}%)"
            )

    # Numeric stats
    numeric_cols = [c for c in df.columns if df[c].dtype in (pl.Float64, pl.Float32, pl.Int64, pl.Int32, pl.Int16, pl.Int8)]
    for col_name in numeric_cols:
        col = df[col_name].drop_nulls()
        if len(col) == 0:
            continue

        stats = {
            "column": col_name,
            "min": float(col.min()),
            "max": float(col.max()),
            "mean": round(float(col.mean()), 2),
            "median": round(float(col.median()), 2),
            "std": round(float(col.std()), 2) if len(col) > 1 else 0,
        }

        # Simple outlier detection (values beyond 3 std devs)
        if stats["std"] > 0:
            lower = stats["mean"] - 3 * stats["std"]
            upper = stats["mean"] + 3 * stats["std"]
            outliers = col.filter((col < lower) | (col > upper)).len()
            if outliers > 0:
                stats["outlier_count"] = outliers
                result["data_quality"]["issues"].append(
                    f"Column '{col_name}' has {outliers} potential outlier(s)"
                )

        result["numeric_stats"].append(stats)

    # Categorical stats (string/categorical columns)
    cat_cols = [c for c in df.columns if df[c].dtype == pl.Utf8]
    for col_name in cat_cols:
        col = df[col_name].drop_nulls()
        if len(col) == 0:
            continue

        value_counts = col.value_counts().sort("count", descending=True).head(10)
        top_values = [
            {"value": row[col_name], "count": row["count"]}
            for row in value_counts.to_dicts()
        ]

        result["categorical_stats"].append({
            "column": col_name,
            "unique_values": col.n_unique(),
            "top_values": top_values,
        })

    # Duplicate rows
    dup_count = len(df) - df.unique().shape[0]
    result["data_quality"]["duplicate_rows"] = dup_count
    if dup_count > 0:
        result["data_quality"]["issues"].append(f"{dup_count} duplicate row(s) detected")

    return result


def _human_size(size_bytes: int) -> str:
    """Convert bytes to human-readable string."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def main():
    parser = argparse.ArgumentParser(
        description="Analyze a CSV file and output structured statistics as JSON."
    )
    parser.add_argument("csv_file", help="Path to the CSV file to analyze")
    parser.add_argument(
        "--max-rows", type=int, default=10000,
        help="Maximum rows to analyze (default: 10000, use -1 for all)"
    )
    parser.add_argument(
        "--delimiter", default=None,
        help="CSV delimiter (default: auto-detect)"
    )

    args = parser.parse_args()
    result = analyze_csv(args.csv_file, args.max_rows, args.delimiter)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
