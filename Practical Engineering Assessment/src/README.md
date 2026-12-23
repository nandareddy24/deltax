# Configuration Management Service

A simple, clean, in-memory Python configuration service matching the problem specification, using only the standard library.

## Problem Rules

1. Configuration keys are case-insensitive.
2. Setting an existing key updates its value (no duplicates).
3. Missing keys return a well-defined result.
4. Different basic Python data types are supported.

## Requirements

- Python **3.12.0** (only version tested in this environment)
- No third-party packages required

## Project Structure

```text
Practical Engineering Assessment/
    └── src/
        ├── config_service.py       # ConfigurationService class
        ├── main.py                 # Runnable demo
        ├── test_config_service.py  # unittest suite (16 tests)
        ├── README.md               # Usage and API reference
        └── DESIGN.md               # Design choices and limitations
```

## API

| Method | Returns | Behavior |
| --- | --- | --- |
| `set(key, value)` | `None` | Normalizes `key`, stores a deep copy of `value`, or updates if it already exists. |
| `get(key, default=None)` | `Any` | Returns a deep copy of the stored value, or `default` (`None`) if missing. |
| `remove(key)` | `bool` | Deletes `key` and returns `True` if present, otherwise `False`. |
| `contains(key)` | `bool` | Returns `True` if `key` exists (even for `None`, `False`, `0`, `""`). |

## Supported Data Types

Strings, integers, floats, Booleans (kept distinct from `int`), `None`, lists, tuples, dictionaries, sets, and nested combinations.

## Error Handling

| Condition | Result |
| --- | --- |
| Non-string key (`None`, `123`, `True`, `[]`, `{}`) | Raises `TypeError` |
| Empty or whitespace-only key (`""`, `"   "`, `"\t\n"`) | Raises `ValueError` |
| Non-copyable or overly nested value in `set()` | `deepcopy()` raises `TypeError` / `RecursionError`; existing data stays unchanged |
| Missing key in `get` / `remove` / `contains` | Returns `default` (`None`) / `False` / `False` |

## Usage

```python
from config_service import ConfigurationService

config = ConfigurationService()
config.set("DatabaseTimeout", 30)
config.set("MaxRetryCount", 3)
config.set("FeatureXEnabled", True)

print(config.get("databasetimeout"))       # 30
print(config.contains("FEATUREXENABLED"))  # True

config.set("DATABASETIMEOUT", 60)
print(config.get("DatabaseTimeout"))       # 60

print(config.get("MissingKey"))            # None
print(config.get("MissingKey", "default")) # "default"

print(config.remove("featurexenabled"))    # True
print(config.remove("featurexenabled"))    # False
```

## Running & Testing

From inside `Practical Engineering Assessment/src/`:

```bash
# Check Python version (tested on Python 3.12.0)
python --version

# Run the demo program
python main.py

# Run all 16 unit tests
python -m unittest -v test_config_service.py
```

Or from `Practical Engineering Assessment/`:

```bash
# Run the demo from the project root
python src/main.py

# Discover and run all 16 unit tests inside src/
python -m unittest discover -s src -v
```

See [DESIGN.md](DESIGN.md) for design decisions, complexity, and limitations.
