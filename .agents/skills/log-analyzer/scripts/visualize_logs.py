# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Log Visualizer — Generate ASCII charts from log data.

Usage:
    python visualize_logs.py <log_file> --chart <timeline|levels|services>

Options:
    --chart TYPE    Chart type: timeline, levels, or services
    --width N       Chart width in characters (default: 50)
    --help          Show this help message

Examples:
    python visualize_logs.py logs.json --chart levels
    python visualize_logs.py logs.json --chart services
    python visualize_logs.py logs.json --chart timeline
"""

import argparse
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


LEVEL_ICONS = {
    "DEBUG": "🔵",
    "INFO": "🟢",
    "WARNING": "🟡",
    "ERROR": "🔴",
}


def load_logs(file_path: str) -> list:
    """Load logs from JSON array or JSONL format."""
    path = Path(file_path)
    if not path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    content = path.read_text().strip()
    if content.startswith("["):
        return json.loads(content)

    entries = []
    for line in content.splitlines():
        line = line.strip()
        if line:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return entries


def levels_chart(entries: list, width: int = 50) -> str:
    """Bar chart of log level distribution."""
    counts = Counter(e.get("level", "UNKNOWN") for e in entries)
    total = sum(counts.values())
    max_count = max(counts.values()) if counts else 1

    # Order: DEBUG, INFO, WARNING, ERROR
    level_order = ["DEBUG", "INFO", "WARNING", "ERROR"]
    sorted_levels = [l for l in level_order if l in counts]
    sorted_levels += [l for l in counts if l not in level_order]

    lines = [f"\n📊 Log Level Distribution ({total} entries)\n{'─' * 65}"]
    for level in sorted_levels:
        count = counts[level]
        pct = count / total * 100
        bar_len = int(count / max_count * width)
        bar = "█" * bar_len
        icon = LEVEL_ICONS.get(level, "⚪")
        lines.append(f"  {icon} {level:<10} │ {bar} {count} ({pct:.1f}%)")
    lines.append(f"{'─' * 65}")
    return "\n".join(lines)


def services_chart(entries: list, width: int = 50) -> str:
    """Bar chart of events per service."""
    counts = Counter(e.get("service", "unknown") for e in entries)
    total = sum(counts.values())
    max_count = max(counts.values()) if counts else 1
    max_label = max(len(s) for s in counts) if counts else 7

    lines = [f"\n🏢 Events by Service ({total} entries)\n{'─' * (max_label + width + 15)}"]
    for service, count in counts.most_common():
        pct = count / total * 100
        bar_len = int(count / max_count * width)
        bar = "█" * bar_len
        lines.append(f"  {service:<{max_label}} │ {bar} {count} ({pct:.1f}%)")
    lines.append(f"{'─' * (max_label + width + 15)}")
    return "\n".join(lines)


def timeline_chart(entries: list, width: int = 60) -> str:
    """Timeline of events with level indicators."""
    # Parse timestamps and sort
    timed = []
    for e in entries:
        ts = e.get("timestamp")
        if ts:
            try:
                dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                timed.append((dt, e))
            except (ValueError, AttributeError):
                pass

    if not timed:
        return "Error: No valid timestamps found in log entries."

    timed.sort(key=lambda x: x[0])

    lines = [f"\n⏱️  Event Timeline ({len(timed)} entries)\n{'─' * 80}"]
    for dt, entry in timed:
        time_str = dt.strftime("%H:%M:%S")
        level = entry.get("level", "???")
        icon = LEVEL_ICONS.get(level, "⚪")
        service = entry.get("service", "unknown")
        message = entry.get("message", "")
        # Truncate long messages
        if len(message) > 45:
            message = message[:42] + "..."
        lines.append(f"  {time_str} {icon} [{service:<16}] {message}")
    lines.append(f"{'─' * 80}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Generate ASCII charts from log data."
    )
    parser.add_argument("log_file", help="Path to the log file")
    parser.add_argument(
        "--chart", required=True, choices=["timeline", "levels", "services"],
        help="Chart type: timeline, levels, or services"
    )
    parser.add_argument("--width", type=int, default=50, help="Chart width (default: 50)")

    args = parser.parse_args()
    entries = load_logs(args.log_file)

    if args.chart == "timeline":
        print(timeline_chart(entries, args.width))
    elif args.chart == "levels":
        print(levels_chart(entries, args.width))
    elif args.chart == "services":
        print(services_chart(entries, args.width))


if __name__ == "__main__":
    main()
