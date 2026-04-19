# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0.0",
# ]
# ///
"""
CSV Visualizer — Generate text-based charts from CSV data.

Usage:
    python visualize.py <csv_file> --column <name> --chart <bar|hist|top>

Options:
    --column NAME   Column to visualize
    --chart TYPE    Chart type: bar (categorical), hist (numeric), top (top N values)
    --top-n N       Number of top values to show (default: 10)
    --width N       Chart width in characters (default: 50)
    --help          Show this help message

Output:
    ASCII text chart printed to stdout.

Examples:
    python visualize.py sales.csv --column region --chart bar
    python visualize.py sales.csv --column revenue --chart hist
    python visualize.py sales.csv --column product --chart top --top-n 5
"""

import argparse
import sys
from pathlib import Path

import polars as pl


def bar_chart(df: pl.DataFrame, column: str, width: int = 50) -> str:
    """Generate ASCII bar chart for categorical column."""
    counts = df[column].value_counts().sort("count", descending=True)
    max_count = counts["count"].max()
    max_label = max(len(str(v)) for v in counts[column].to_list())

    lines = [f"\n📊 Bar Chart: {column}\n{'─' * (max_label + width + 10)}"]

    for row in counts.to_dicts():
        label = str(row[column]).ljust(max_label)
        bar_len = int(row["count"] / max_count * width)
        bar = "█" * bar_len
        lines.append(f"  {label} │ {bar} {row['count']}")

    lines.append(f"{'─' * (max_label + width + 10)}")
    return "\n".join(lines)


def histogram(df: pl.DataFrame, column: str, bins: int = 10, width: int = 50) -> str:
    """Generate ASCII histogram for numeric column."""
    col = df[column].drop_nulls()
    if len(col) == 0:
        return f"Error: Column '{column}' has no non-null values."

    min_val = float(col.min())
    max_val = float(col.max())
    bin_width = (max_val - min_val) / bins if max_val != min_val else 1

    bin_counts = []
    for i in range(bins):
        lo = min_val + i * bin_width
        hi = lo + bin_width
        if i == bins - 1:
            count = col.filter((col >= lo) & (col <= hi)).len()
        else:
            count = col.filter((col >= lo) & (col < hi)).len()
        bin_counts.append((lo, hi, count))

    max_count = max(c for _, _, c in bin_counts)

    lines = [f"\n📊 Histogram: {column}\n{'─' * 70}"]

    for lo, hi, count in bin_counts:
        label = f"{lo:>10.1f} - {hi:<10.1f}"
        bar_len = int(count / max_count * width) if max_count > 0 else 0
        bar = "█" * bar_len
        lines.append(f"  {label} │ {bar} {count}")

    lines.append(f"{'─' * 70}")
    lines.append(f"  Total: {len(col)} values | Min: {min_val:.2f} | Max: {max_val:.2f}")
    return "\n".join(lines)


def top_values(df: pl.DataFrame, column: str, n: int = 10, width: int = 50) -> str:
    """Show top N most frequent values."""
    counts = df[column].value_counts().sort("count", descending=True).head(n)
    total = len(df)
    max_count = counts["count"].max()
    max_label = max(len(str(v)) for v in counts[column].to_list())

    lines = [f"\n🏆 Top {n} Values: {column}\n{'─' * (max_label + width + 15)}"]

    for i, row in enumerate(counts.to_dicts(), 1):
        label = str(row[column]).ljust(max_label)
        pct = row["count"] / total * 100
        bar_len = int(row["count"] / max_count * width)
        bar = "█" * bar_len
        lines.append(f"  {i:>2}. {label} │ {bar} {row['count']} ({pct:.1f}%)")

    lines.append(f"{'─' * (max_label + width + 15)}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Generate text-based charts from CSV data."
    )
    parser.add_argument("csv_file", help="Path to the CSV file")
    parser.add_argument("--column", required=True, help="Column name to visualize")
    parser.add_argument(
        "--chart", required=True, choices=["bar", "hist", "top"],
        help="Chart type: bar (categorical), hist (numeric), top (top N values)"
    )
    parser.add_argument("--top-n", type=int, default=10, help="Number of top values (default: 10)")
    parser.add_argument("--width", type=int, default=50, help="Chart width in characters (default: 50)")

    args = parser.parse_args()

    path = Path(args.csv_file)
    if not path.exists():
        print(f"Error: File not found: {args.csv_file}", file=sys.stderr)
        sys.exit(1)

    try:
        df = pl.read_csv(args.csv_file, infer_schema_length=1000, ignore_errors=True)
    except Exception as e:
        print(f"Error: Failed to read CSV: {e}", file=sys.stderr)
        sys.exit(2)

    if args.column not in df.columns:
        print(
            f"Error: Column '{args.column}' not found. "
            f"Available columns: {', '.join(df.columns)}",
            file=sys.stderr,
        )
        sys.exit(3)

    if args.chart == "bar":
        print(bar_chart(df, args.column, args.width))
    elif args.chart == "hist":
        print(histogram(df, args.column, width=args.width))
    elif args.chart == "top":
        print(top_values(df, args.column, args.top_n, args.width))


if __name__ == "__main__":
    main()
