# Weave Query Filter Syntax

> Load this file when using `--filter` option with query_traces.py for advanced filtering beyond the built-in options.

## Contents

1. [Basic Structure](#basic-structure)
2. [Comparison Operators](#comparison-operators)
3. [Logical Operators](#logical-operators)
4. [Field Access](#field-access)
5. [Complete Examples](#complete-examples)

---

## Basic Structure

```python
filters = {
    "$expr": {
        "<operator>": [<operand1>, <operand2>]
    }
}
```

---

## Comparison Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `$eq` | Equals | `{"$eq": [{"$getField": "status"}, {"$literal": "success"}]}` |
| `$gt` | Greater than | `{"$gt": [{"$getField": "latency_ms"}, {"$literal": 1000}]}` |
| `$gte` | Greater or equal | `{"$gte": [{"$getField": "latency_ms"}, {"$literal": 500}]}` |
| `$in` | In array | `{"$in": [{"$getField": "model"}, {"$literal": ["gpt-4", "gpt-4o"]}]}` |
| `$contains` | Substring (case-insensitive) | `{"$contains": [{"$getField": "output"}, {"$literal": "error"}]}` |

---

## Logical Operators

### $and
```python
{
    "$and": [
        {"$eq": [{"$getField": "status"}, {"$literal": "success"}]},
        {"$gt": [{"$getField": "latency_ms"}, {"$literal": 100}]}
    ]
}
```

### $or
```python
{
    "$or": [
        {"$eq": [{"$getField": "model"}, {"$literal": "gpt-4"}]},
        {"$eq": [{"$getField": "model"}, {"$literal": "gpt-4o"}]}
    ]
}
```

### $not
```python
{
    "$not": {"$eq": [{"$getField": "status"}, {"$literal": "error"}]}
}
```

---

## Field Access

### $getField

Access fields using dot notation:

| Field Path | Description |
|------------|-------------|
| `status` | Trace status |
| `latency_ms` | Execution time |
| `attributes.model` | Model name |
| `inputs.prompt` | Input prompt |
| `output.content` | Output content |

### $literal

Wrap constant values:
```python
{"$literal": "gpt-4o"}      # String
{"$literal": 1000}          # Number
{"$literal": ["a", "b"]}    # Array
```

---

## Complete Examples

### Filter by Model and Success Status
```python
filters = {
    "$expr": {
        "$and": [
            {"$eq": [{"$getField": "attributes.model"}, {"$literal": "gpt-4o"}]},
            {"$eq": [{"$getField": "status"}, {"$literal": "success"}]}
        ]
    }
}
```

### Find Slow Traces (>5s)
```python
filters = {
    "$expr": {
        "$gt": [{"$getField": "latency_ms"}, {"$literal": 5000}]
    }
}
```

### Search Output for Errors
```python
filters = {
    "$expr": {
        "$contains": [{"$getField": "output.content"}, {"$literal": "error"}]
    }
}
```

### Root Traces Only
```python
filters = {"trace_roots_only": True}
```

---

## Using with query_traces.py

Pass the filter as JSON string to `--filter`:

```bash
python scripts/query_traces.py my-team my-project \
    --filter '{"$expr": {"$gt": [{"$getField": "latency_ms"}, {"$literal": 5000}]}}'
```

The script also provides simpler options for common filters:
- `--status success` instead of complex $eq filter
- `--model gpt-4o` instead of $getField filter
- `--min-latency 5000` instead of $gt filter
