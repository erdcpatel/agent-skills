# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Log Analyzer — Parse and analyze structured log files.

Usage:
    python analyze_logs.py <log_file> [--level LEVEL] [--service NAME] [--top-n N]

Options:
    --level LEVEL     Filter by log level (e.g., ERROR, WARNING)
    --service NAME    Filter by service name
    --top-n N         Number of top patterns to show (default: 10)
    --help            Show this help message

Output:
    JSON analysis report printed to stdout.

Examples:
    python analyze_logs.py logs.json
    python analyze_logs.py logs.json --level ERROR
    python analyze_logs.py logs.json --service api-gateway
"""

import argparse
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Optional


def load_logs(file_path: str) -> list:
    """Load logs from JSON array or JSONL format."""
    path = Path(file_path)
    if not path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    content = path.read_text().strip()

    # Try JSON array first
    if content.startswith("["):
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON array: {e}", file=sys.stderr)
            sys.exit(2)

    # Try JSONL (one object per line)
    entries = []
    for i, line in enumerate(content.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            print(f"Warning: Skipping invalid JSON on line {i}", file=sys.stderr)
    return entries


def analyze_logs(
    entries: list,
    level_filter: Optional[str] = None,
    service_filter: Optional[str] = None,
    top_n: int = 10,
) -> dict:
    """Analyze log entries and return structured findings."""

    # Apply filters
    filtered = entries
    if level_filter:
        filtered = [e for e in filtered if e.get("level", "").upper() == level_filter.upper()]
    if service_filter:
        filtered = [e for e in filtered if e.get("service", "") == service_filter]

    if not filtered:
        return {
            "overview": {"total_entries": 0, "note": "No entries match the applied filters"},
            "level_counts": {},
            "service_counts": {},
            "errors": [],
            "patterns": [],
            "timing": {},
            "findings": ["No log entries matched the specified filters"],
            "recommendations": [],
        }

    # Overview
    timestamps = []
    for e in filtered:
        ts = e.get("timestamp")
        if ts:
            try:
                timestamps.append(datetime.fromisoformat(ts.replace("Z", "+00:00")))
            except (ValueError, AttributeError):
                pass

    overview = {
        "total_entries": len(filtered),
        "total_unfiltered": len(entries),
    }
    if timestamps:
        timestamps.sort()
        overview["time_start"] = str(timestamps[0])
        overview["time_end"] = str(timestamps[-1])
        duration = timestamps[-1] - timestamps[0]
        overview["duration_minutes"] = round(duration.total_seconds() / 60, 1)

    # Log level counts
    level_counts = Counter(e.get("level", "UNKNOWN") for e in filtered)

    # Service counts
    service_counts = Counter(e.get("service", "unknown") for e in filtered)

    # Extract errors
    errors = []
    for e in filtered:
        if e.get("level", "").upper() == "ERROR":
            errors.append({
                "timestamp": e.get("timestamp"),
                "service": e.get("service"),
                "message": e.get("message"),
                "request_id": e.get("request_id"),
            })

    # Message patterns (group similar messages)
    message_counts = Counter(e.get("message", "") for e in filtered)
    patterns = [
        {"message": msg, "count": count}
        for msg, count in message_counts.most_common(top_n)
    ]

    # Timing analysis (for entries with duration_ms)
    durations = []
    for e in filtered:
        if "duration_ms" in e and e["duration_ms"] is not None:
            durations.append({
                "duration_ms": e["duration_ms"],
                "message": e.get("message", ""),
                "service": e.get("service", ""),
                "timestamp": e.get("timestamp", ""),
            })

    timing = {}
    if durations:
        ms_values = [d["duration_ms"] for d in durations]
        timing["count"] = len(ms_values)
        timing["min_ms"] = min(ms_values)
        timing["max_ms"] = max(ms_values)
        timing["avg_ms"] = round(sum(ms_values) / len(ms_values), 1)
        timing["slow_requests"] = [
            d for d in durations if d["duration_ms"] > 1000
        ]

    # Correlated events (entries sharing request_id)
    request_groups = {}
    for e in filtered:
        rid = e.get("request_id")
        if rid:
            request_groups.setdefault(rid, []).append(e)
    correlations = [
        {"request_id": rid, "events": events}
        for rid, events in request_groups.items()
        if len(events) > 1
    ]

    # Generate findings
    findings = []
    error_count = level_counts.get("ERROR", 0)
    warn_count = level_counts.get("WARNING", 0)

    if error_count > 0:
        error_services = set(e["service"] for e in errors if e.get("service"))
        findings.append(
            f"{error_count} error(s) detected across {len(error_services)} service(s): "
            f"{', '.join(sorted(error_services))}"
        )

    if warn_count > 0:
        findings.append(f"{warn_count} warning(s) detected")

    if timing.get("slow_requests"):
        findings.append(
            f"{len(timing['slow_requests'])} slow request(s) detected (>1000ms)"
        )

    # Check for repeated error messages
    for msg, count in message_counts.items():
        if count > 1:
            findings.append(f"Repeated message: \"{msg}\" ({count} occurrences)")

    if not findings:
        findings.append("No significant anomalies detected in the log entries")

    # Generate recommendations
    recommendations = []
    if error_count > 0:
        for err in errors:
            msg = err.get("message", "")
            if "timeout" in msg.lower() or "connection" in msg.lower():
                recommendations.append(
                    f"Investigate connectivity issues in '{err.get('service', 'unknown')}'"
                )
            elif "failed" in msg.lower():
                recommendations.append(
                    f"Review failure handling in '{err.get('service', 'unknown')}'"
                )

    if timing.get("slow_requests"):
        slow_services = set(r["service"] for r in timing["slow_requests"])
        for svc in slow_services:
            recommendations.append(f"Optimize performance in '{svc}' (slow requests detected)")

    if warn_count > 2:
        recommendations.append("High warning count — review warning patterns for preventive action")

    # Deduplicate recommendations
    recommendations = list(dict.fromkeys(recommendations))

    return {
        "overview": overview,
        "level_counts": dict(level_counts),
        "service_counts": dict(service_counts),
        "errors": errors,
        "patterns": patterns,
        "timing": timing,
        "correlations": correlations[:5],  # Limit to top 5
        "findings": findings,
        "recommendations": recommendations,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Analyze structured log files (JSON/JSONL) and output findings as JSON."
    )
    parser.add_argument("log_file", help="Path to the log file")
    parser.add_argument("--level", default=None, help="Filter by log level (e.g., ERROR)")
    parser.add_argument("--service", default=None, help="Filter by service name")
    parser.add_argument("--top-n", type=int, default=10, help="Top N patterns to show (default: 10)")

    args = parser.parse_args()
    entries = load_logs(args.log_file)
    result = analyze_logs(entries, args.level, args.service, args.top_n)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
