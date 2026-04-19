# Polars Cheatsheet — Quick Reference

Common Polars operations for data analysis. Consult this when performing complex
transformations.

## Reading Data

```python
import polars as pl

# CSV
df = pl.read_csv("data.csv")
df = pl.scan_csv("large.csv")       # Lazy — good for large files

# JSON
df = pl.read_json("data.json")

# With options
df = pl.read_csv("data.csv",
    separator=",",
    has_header=True,
    infer_schema_length=1000,
    null_values=["NA", "null", ""],
    ignore_errors=True,
)
```

## Selecting and Filtering

```python
# Select columns
df.select("col1", "col2")
df.select(pl.col("col1"), pl.col("col2") * 2)

# Filter rows
df.filter(pl.col("age") > 30)
df.filter((pl.col("dept") == "Engineering") & (pl.col("salary") > 100000))

# Filter nulls
df.filter(pl.col("email").is_not_null())
df.drop_nulls(subset=["email", "name"])
```

## Aggregations

```python
# Basic stats
df.select(
    pl.col("salary").mean().alias("avg_salary"),
    pl.col("salary").median().alias("median_salary"),
    pl.col("salary").std().alias("std_salary"),
    pl.col("salary").min().alias("min_salary"),
    pl.col("salary").max().alias("max_salary"),
)

# Group by
df.group_by("department").agg(
    pl.col("salary").mean().alias("avg_salary"),
    pl.col("name").count().alias("headcount"),
    pl.col("salary").sum().alias("total_comp"),
)

# Multiple aggregations
df.group_by("region", "category").agg(
    pl.col("revenue").sum().alias("total_revenue"),
    pl.col("units").sum().alias("total_units"),
    pl.col("revenue").mean().alias("avg_order"),
)
```

## Transformations

```python
# Add columns
df.with_columns(
    (pl.col("revenue") - pl.col("cost")).alias("profit"),
    (pl.col("revenue") / pl.col("units")).alias("unit_price"),
)

# Rename
df.rename({"old_name": "new_name"})

# Cast types
df.with_columns(pl.col("date_str").str.strptime(pl.Date, "%Y-%m-%d"))

# Sort
df.sort("revenue", descending=True)
df.sort(["region", "revenue"], descending=[False, True])
```

## Joins

```python
# Inner join
df1.join(df2, on="id", how="inner")

# Left join with different column names
df1.join(df2, left_on="user_id", right_on="id", how="left")
```

## Window Functions

```python
# Rank within groups
df.with_columns(
    pl.col("salary").rank(descending=True).over("department").alias("salary_rank")
)

# Running total
df.with_columns(
    pl.col("revenue").cum_sum().over("region").alias("cumulative_revenue")
)
```

## String Operations

```python
df.with_columns(
    pl.col("name").str.to_uppercase(),
    pl.col("email").str.contains("@company.com"),
    pl.col("phone").str.replace_all(r"[^0-9]", ""),
)
```

## Handling Dates

```python
# Parse dates
df.with_columns(
    pl.col("date").str.strptime(pl.Date, "%Y-%m-%d"),
    pl.col("timestamp").str.strptime(pl.Datetime, "%Y-%m-%dT%H:%M:%SZ"),
)

# Extract components
df.with_columns(
    pl.col("date").dt.year().alias("year"),
    pl.col("date").dt.month().alias("month"),
    pl.col("date").dt.weekday().alias("day_of_week"),
)
```

## Output

```python
# To dict
result = df.to_dicts()

# To CSV
df.write_csv("output.csv")

# To JSON
df.write_json("output.json")

# Display
print(df)
print(df.head(10))
print(df.describe())
```
