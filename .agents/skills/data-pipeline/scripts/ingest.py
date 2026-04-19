# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "polars>=1.0.0",
# ]
# ///
"""
Data Ingestor — Load and normalize data files into CSV format.

Usage:
    python ingest.py <source_file> --output <output_file> [--dry-run]

Options:
    --output FILE   Output CSV file path
    --dry-run       Preview what would happen without writing files
    --help          Show this help message

Supported formats: CSV, TSV, JSON (as JSON array)

Exit codes:
    0 — Success
    1 — File not found
    2 — Unsupported format
    3 — Parse error

Examples:
    python ingest.py data/sales.csv --output ingested.csv
    python ingest.py data/logs.json --output ingested.csv
    python ingest.py data/report.tsv --output ingested.csv --dry-run
"""

import argparse
import json
import sys
from pathlib import Path

import polars as pl


def ingest(source: str, output: str, dry_run: bool = False) -> dict:
    """Load a data file and normalize to CSV."""
    path = Path(source)
    if not path.exists():
        print(f"Error: File not found: {source}", file=sys.stderr)
        sys.exit(1)

    ext = path.suffix.lower()
    result = {"source": source, "format": ext, "dry_run": dry_run}

    try:
        match ext:
            case ".csv":
                df = pl.read_csv(source, infer_schema_length=1000, ignore_errors=True)
            case ".tsv":
                df = pl.read_csv(source, separator="\t", infer_schema_length=1000, ignore_errors=True)
            case ".json":
                with open(source) as f:
                    data = json.load(f)
                if isinstance(data, list):
                    df = pl.DataFrame(data)
                else:
                    print("Error: JSON must be an array of objects", file=sys.stderr)
                    sys.exit(2)
            case _:
                print(f"Error: Unsupported format: {ext}. Supported: .csv, .tsv, .json", file=sys.stderr)
                sys.exit(2)
    except Exception as e:
        print(f"Error: Failed to parse {source}: {e}", file=sys.stderr)
        sys.exit(3)

    result["rows"] = len(df)
    result["columns"] = len(df.columns)
    result["column_names"] = df.columns
    result["output"] = output

    if dry_run:
        result["action"] = "DRY RUN — no files written"
        print(json.dumps(result, indent=2))
        return result

    df.write_csv(output)
    result["action"] = f"Wrote {len(df)} rows to {output}"
    print(json.dumps(result, indent=2))
    return result


def main():
    parser = argparse.ArgumentParser(description="Load and normalize data files into CSV format.")
    parser.add_argument("source_file", help="Path to source data file")
    parser.add_argument("--output", required=True, help="Output CSV file path")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")

    args = parser.parse_args()
    ingest(args.source_file, args.output, args.dry_run)


if __name__ == "__main__":
    main()
