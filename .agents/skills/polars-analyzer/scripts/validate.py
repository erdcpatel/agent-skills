# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Validate analysis output against expected schema.

Usage:
    python validate.py <json_file>

Checks:
    - Required fields are present
    - Values are within expected ranges
    - Consistency between fields

Exit codes:
    0 — Validation passed
    1 — File not found
    2 — Invalid JSON
    3 — Validation failed

Examples:
    python validate.py output/analysis_report.json
    echo '{"report_type": "summary", ...}' | python validate.py -
"""

import json
import sys
from pathlib import Path


def validate(data: dict) -> list[str]:
    """Validate analysis report data. Returns list of error messages."""
    errors = []

    # Check report type
    if "report_type" not in data:
        errors.append("Missing required field: 'report_type'")
        return errors  # Can't validate further without type

    if data["report_type"] not in ("summary", "clean", "full"):
        errors.append(f"Invalid report_type: '{data['report_type']}'. Must be: summary, clean, full")

    # Check overview
    if "overview" not in data:
        errors.append("Missing required field: 'overview'")
    else:
        ov = data["overview"]
        if ov.get("rows", 0) <= 0:
            errors.append("overview.rows must be > 0 (non-empty dataset)")
        if ov.get("columns", 0) <= 0:
            errors.append("overview.columns must be > 0")

    # Check columns list
    if "columns" not in data or len(data.get("columns", [])) == 0:
        errors.append("'columns' list must be non-empty")
    else:
        for col in data["columns"]:
            if "name" not in col:
                errors.append("Column entry missing 'name' field")
            if "null_pct" in col and not (0 <= col["null_pct"] <= 100):
                errors.append(f"Column '{col.get('name', '?')}': null_pct must be 0-100, got {col['null_pct']}")

    # Check data quality
    if "data_quality" in data:
        dq = data["data_quality"]
        if "score" in dq and not (0 <= dq["score"] <= 1):
            errors.append(f"data_quality.score must be 0-1, got {dq['score']}")

    # Check numeric stats (if present)
    for stat in data.get("numeric_analysis", []):
        if "min" in stat and "max" in stat:
            if stat["min"] > stat["max"]:
                errors.append(f"Column '{stat.get('column', '?')}': min ({stat['min']}) > max ({stat['max']})")
        if "median" in stat and "min" in stat and "max" in stat:
            if stat["median"] < stat["min"] or stat["median"] > stat["max"]:
                errors.append(f"Column '{stat.get('column', '?')}': median outside min-max range")

    # Full report checks
    if data.get("report_type") == "full":
        if not data.get("findings"):
            errors.append("Full report must include non-empty 'findings' list")
        if not data.get("recommendations"):
            errors.append("Full report must include non-empty 'recommendations' list")

    return errors


def main():
    if len(sys.argv) != 2:
        print("Usage: python validate.py <json_file>", file=sys.stderr)
        print("       echo '{...}' | python validate.py -", file=sys.stderr)
        sys.exit(2)

    source = sys.argv[1]

    if source == "-":
        raw = sys.stdin.read()
    else:
        path = Path(source)
        if not path.exists():
            print(f"Error: File not found: {source}", file=sys.stderr)
            sys.exit(1)
        raw = path.read_text()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}", file=sys.stderr)
        sys.exit(2)

    errors = validate(data)

    result = {
        "valid": len(errors) == 0,
        "errors": errors,
        "checks_run": 8,
        "checks_passed": 8 - len(errors),
    }

    print(json.dumps(result, indent=2))
    sys.exit(0 if result["valid"] else 3)


if __name__ == "__main__":
    main()
