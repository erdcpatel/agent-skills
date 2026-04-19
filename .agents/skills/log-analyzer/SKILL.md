---
name: log-analyzer
description: >
  Analyze structured log files (JSON, JSONL) to find errors, patterns, and
  anomalies. Use when the user wants to analyze logs, find errors, detect
  patterns in log data, investigate incidents, or understand what happened
  in a system. Also use when they mention log levels, error spikes, or
  service health from log data.
compatibility: Requires Python 3.11+ and uv (or pip).
metadata:
  author: agent-skills-demo
  version: "1.0"
---

# Log Analyzer

Parse and analyze structured log files to surface errors, patterns, and insights.

## When to Use

Use this skill when:
- The user wants to analyze JSON or structured log files
- They're investigating errors or incidents
- They want log level summaries or error patterns
- They want to understand service health from log data

## Workflow

### Step 1: Analyze the logs

Run the analysis script to get structured findings:

```bash
python3 scripts/analyze_logs.py <log_file>
```

Options:
- `--level ERROR` — Filter to a specific log level
- `--service api-gateway` — Filter to a specific service
- `--top-n 10` — Number of top patterns to show (default: 10)

The script outputs JSON with:
- Log level counts (INFO, WARNING, ERROR, DEBUG)
- Per-service breakdown
- Error patterns and repeated messages
- Timing analysis (slow requests, duration stats)
- Correlated events (e.g., errors followed by recoveries)

### Step 2: Visualize (optional)

Generate ASCII visualizations of log patterns:

```bash
python3 scripts/visualize_logs.py <log_file> --chart <timeline|levels|services>
```

Charts:
- `timeline` — events plotted by time with level indicators
- `levels` — bar chart of log level distribution
- `services` — bar chart of events per service

### Step 3: Present results

Format findings into a clear report:

```markdown
## 📋 Log Analysis Report: <filename>

### Overview
- **Total entries**: N
- **Time range**: start → end
- **Services**: N services detected

### Log Level Distribution
| Level | Count | % |
|-------|-------|---|

### Key Findings
1. ⚠️ N errors detected across M services
2. 🔍 Pattern: repeated "Database connection timeout" (N occurrences)

### Error Details
| Time | Service | Message |
|------|---------|---------|

### Recommendations
- Investigate database connectivity issues
- Review rate limiting for client c-15
```

## Supported Formats

See `references/log-formats.md` for details on supported log formats.

The primary format is JSON arrays or JSON Lines (JSONL) with these fields:
- `timestamp` — ISO 8601 datetime
- `level` — Log level (INFO, WARNING, ERROR, DEBUG)
- `service` — Service name
- `message` — Log message
- Additional fields are preserved and analyzed

## Gotchas

- The script handles both JSON arrays (`[{...}, {...}]`) and JSONL (one JSON
  object per line) automatically.
- Timestamps must be ISO 8601 format for timeline analysis to work.
- Service names are case-sensitive — normalize if needed.
- For very large log files (>100MB), consider filtering by level or service
  first to reduce processing time.
