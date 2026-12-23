# Design Notes — Configuration Management Service

Short rationale for the minimal implementation in [config_service.py](config_service.py).

## Design Decisions

- **Dictionary (`dict[str, Any]`)**: Gives average `O(1)` lookup, update, and deletion, and prevents duplicate keys because each normalized key maps to one entry.
- **`key.strip().casefold()`**: Trims accidental surrounding spaces/tabs/newlines and handles full Unicode case folding (e.g. `"Straße"`/`"STRASSE"` → `"strasse"`), while behaving identically to `lower()` for ASCII.
- **`copy.deepcopy()` on `set()` and `get()`**: Keeps mutable values (like lists and dicts) isolated from external changes. `set()` copies before storing, so failed copies leave old data intact. `get()` returns `default` directly on a miss so sentinel checks (`result is sentinel`) work.
- **Standard exceptions for invalid keys, return values for missing keys**: Non-string keys raise `TypeError`; empty/whitespace keys raise `ValueError`. Missing keys are normal lookups, so `get()` returns `default` (`None`), `remove()` returns `False`, and `contains()` returns `False`.
- **`in` + `del` in `remove()`**: Avoids confusing a stored `None` value with a missing key (unlike `dict.pop(key, None)`).

## Complexity

Let `k` = key length, `m` = value size, `n` = number of stored keys.

| Operation | Average Time | Space Added |
| --- | --- | --- |
| `set(key, value)` | `O(k + m)` | `O(k + m)` |
| `get(key, default)` | `O(k + m)` (`O(k)` on miss) | `O(m)` |
| `remove(key)` | `O(k)` | `O(1)` |
| `contains(key)` | `O(k)` | `O(1)` |

Total space is `O(n + sum(k + m))`.

## Deliberately Omitted (Out of Scope)

To keep the code minimal and focused strictly on the problem statement, the following were intentionally left out:

- **Thread locking** (add `threading.RLock` if shared across threads).
- **Logging** (add `logging` if audit/debug tracing is required by a host app).
- **Persistence** (in-memory only; data is lost when the process exits).
- **Original key casing & enumeration** (only the normalized key is stored).
- **Unicode NFC/NFD normalization** (`"é"` and `"e\u0301"` remain distinct).
