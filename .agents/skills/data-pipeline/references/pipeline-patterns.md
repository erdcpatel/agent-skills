# Common Pipeline Patterns

Reference document for common data pipeline patterns and recipes.

## Pattern 1: Clean and Serve

The most common pattern — load data, clean it, serve it.

```yaml
transforms:
  - type: drop_nulls
    columns: ["id"]
  - type: sort
    by: "created_at"
    descending: true
```

## Pattern 2: Filter and Aggregate

Select a subset and compute summaries.

```yaml
transforms:
  - type: filter
    column: "status"
    operator: "=="
    value: "active"
  - type: add_column
    name: "total"
    expression: "quantity * price"
```

## Pattern 3: Log Analysis

Process application logs for monitoring.

```yaml
transforms:
  - type: filter
    column: "level"
    operator: "!="
    value: "DEBUG"
  - type: sort
    by: "timestamp"
    descending: true
```

## Error Handling Patterns

### Missing Data
- Use `drop_nulls` for required fields only — don't drop rows with optional nulls
- Consider filling nulls with defaults before dropping

### Type Mismatches
- The ingest script auto-infers types
- If types are wrong, add a `rename` step and re-cast in a follow-up transform

### Large Files
- Set `--max-rows` on ingest for sampling
- Use `filter` transforms early to reduce data volume before expensive operations
