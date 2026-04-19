# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "fastapi>=0.115.0",
#     "uvicorn[standard]>=0.30.0",
#     "polars>=1.0.0",
# ]
# ///
"""
Data API Server — Serve processed CSV data via FastAPI.

Usage:
    python serve.py <csv_file> [--port PORT] [--host HOST]

Options:
    --port PORT   Server port (default: 8000)
    --host HOST   Server host (default: 0.0.0.0)
    --help        Show this help message

Endpoints:
    GET /           API info and available endpoints
    GET /data       All records (with ?limit=N&offset=M pagination)
    GET /data/{id}  Single record by row index
    GET /stats      Summary statistics
    GET /health     Health check

Exit codes:
    0 — Server stopped normally
    1 — File not found
    2 — Invalid file

Examples:
    python serve.py transformed_data.csv
    python serve.py data.csv --port 9000
"""

import argparse
import sys
from pathlib import Path

import polars as pl
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


def create_app(csv_path: str) -> FastAPI:
    """Create FastAPI app serving data from a CSV file."""
    path = Path(csv_path)
    if not path.exists():
        print(f"Error: File not found: {csv_path}", file=sys.stderr)
        sys.exit(1)

    try:
        df = pl.read_csv(csv_path, infer_schema_length=1000, ignore_errors=True)
    except Exception as e:
        print(f"Error: Failed to read {csv_path}: {e}", file=sys.stderr)
        sys.exit(2)

    records = df.to_dicts()

    app = FastAPI(
        title=f"Data API — {path.name}",
        description=f"Serving {len(records)} records from {path.name}",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/")
    async def root():
        return {
            "source": path.name,
            "total_records": len(records),
            "columns": df.columns,
            "endpoints": {
                "GET /data": "All records (paginated)",
                "GET /data/{id}": "Single record by index",
                "GET /stats": "Summary statistics",
                "GET /health": "Health check",
            },
        }

    @app.get("/data")
    async def get_data(
        limit: int = Query(default=20, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
    ):
        page = records[offset : offset + limit]
        return {
            "total": len(records),
            "limit": limit,
            "offset": offset,
            "count": len(page),
            "data": page,
        }

    @app.get("/data/{record_id}")
    async def get_record(record_id: int):
        if record_id < 0 or record_id >= len(records):
            raise HTTPException(
                status_code=404,
                detail=f"Record {record_id} not found. Valid range: 0-{len(records) - 1}",
            )
        return records[record_id]

    @app.get("/stats")
    async def get_stats():
        stats = {}
        numeric_cols = [c for c in df.columns if df[c].dtype in (pl.Float64, pl.Int64, pl.Int32)]

        for col in numeric_cols:
            s = df[col].drop_nulls()
            stats[col] = {
                "min": float(s.min()),
                "max": float(s.max()),
                "mean": round(float(s.mean()), 2),
                "median": round(float(s.median()), 2),
            }

        return {
            "total_records": len(records),
            "columns": len(df.columns),
            "numeric_stats": stats,
        }

    @app.get("/health")
    async def health():
        return {"status": "healthy", "records_loaded": len(records)}

    return app


def main():
    parser = argparse.ArgumentParser(description="Serve CSV data via FastAPI.")
    parser.add_argument("csv_file", help="Path to CSV file to serve")
    parser.add_argument("--port", type=int, default=8000, help="Server port (default: 8000)")
    parser.add_argument("--host", default="0.0.0.0", help="Server host (default: 0.0.0.0)")

    args = parser.parse_args()
    app = create_app(args.csv_file)

    print(f"🚀 Starting Data API server...")
    print(f"   Source: {args.csv_file}")
    print(f"   URL: http://localhost:{args.port}")
    print(f"   Docs: http://localhost:{args.port}/docs")
    print()

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
