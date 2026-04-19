# Supported Log Formats

## Primary: JSON Array

A JSON file containing an array of log entry objects:

```json
[
  {"timestamp": "2025-04-01T08:15:30Z", "level": "INFO", "service": "api", "message": "Started"},
  {"timestamp": "2025-04-01T08:16:00Z", "level": "ERROR", "service": "db", "message": "Timeout"}
]
```

## Alternative: JSON Lines (JSONL)

One JSON object per line, no enclosing array:

```
{"timestamp": "2025-04-01T08:15:30Z", "level": "INFO", "service": "api", "message": "Started"}
{"timestamp": "2025-04-01T08:16:00Z", "level": "ERROR", "service": "db", "message": "Timeout"}
```

## Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | string | ISO 8601 datetime (required for timeline) |
| `level` | string | Log level: `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `message` | string | Human-readable log message |

## Optional Fields

| Field | Type | Description |
|-------|------|-------------|
| `service` | string | Service or component that generated the log |
| `request_id` | string | Correlation ID to link related events |
| `duration_ms` | number | Duration in milliseconds (for latency analysis) |
| `user_id` | string | User identifier |
| `status_code` | number | HTTP status code |
| `error_code` | string | Application-specific error code |

Additional fields are preserved and included in the analysis output.
