# Output Schema Reference

The analysis scripts output JSON in a standard schema. This document defines
the expected structure for each report type.

## Summary Report

```json
{
  "report_type": "summary",
  "file": "path/to/file.csv",
  "overview": {
    "rows": 1000,
    "columns": 10,
    "file_size": "42.5 KB",
    "memory_usage": "128.0 KB"
  },
  "columns": [
    {
      "name": "column_name",
      "dtype": "Utf8",
      "non_null": 980,
      "null_count": 20,
      "null_pct": 2.0,
      "unique": 150
    }
  ],
  "data_quality": {
    "score": 0.85,
    "issues": [
      "20 null values in 'email' column",
      "3 duplicate rows detected"
    ]
  }
}
```

## Full Report

Extends summary with:

```json
{
  "report_type": "full",
  "numeric_analysis": [
    {
      "column": "salary",
      "min": 58000,
      "max": 185000,
      "mean": 108750.0,
      "median": 112500.0,
      "std": 35420.5,
      "q1": 75000.0,
      "q3": 140000.0,
      "outliers": 1,
      "skewness": 0.23
    }
  ],
  "categorical_analysis": [
    {
      "column": "department",
      "unique_count": 4,
      "mode": "Engineering",
      "distribution": {
        "Engineering": 8,
        "Sales": 5,
        "Marketing": 4,
        "Operations": 3
      }
    }
  ],
  "correlations": [
    {
      "column_a": "salary",
      "column_b": "experience_years",
      "correlation": 0.87
    }
  ],
  "findings": [
    "Engineering department has the highest average salary ($142K)",
    "3 employees have potential salary outliers",
    "Strong positive correlation between experience and salary (r=0.87)"
  ],
  "recommendations": [
    "Investigate salary outlier in row 19 (Sam Hughes: $999,999)",
    "Fill 5 missing email addresses in employee records",
    "Standardize date format — found 2 inconsistent entries"
  ]
}
```

## Validation Rules

The `validate.py` script checks:

1. `report_type` is present and valid ("summary", "clean", or "full")
2. `overview.rows` > 0 (non-empty dataset)
3. `columns` list is non-empty
4. All `null_pct` values are between 0 and 100
5. Numeric stats have `min <= median <= max`
6. `data_quality.score` is between 0 and 1
7. `findings` list is non-empty for full reports
8. `recommendations` list is non-empty for full reports
