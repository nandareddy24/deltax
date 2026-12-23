"""In-memory, case-insensitive configuration service.

Supports:
    set(key, value)        - Add or update a configuration value.
    get(key, default=None) - Get a value (or default if key is missing).
    remove(key)            - Remove a key if present; return True/False.
    contains(key)          - Check if a key exists (even when value is None).
"""

from copy import deepcopy
from typing import Any


class ConfigurationService:
    """Stores application configuration values as case-insensitive key/value pairs."""

    def __init__(self) -> None:
        # Built-in dict gives O(1) average lookup/update/delete and guarantees
        # one entry per normalized key (no duplicates).
        self._store: dict[str, Any] = {}

    @staticmethod
    def _normalize_key(key: str) -> str:
        """Validate a key and normalize it for case-insensitive matching."""
        # Keys must be strings (reject None, int, bool, list, etc.).
        if not isinstance(key, str):
            raise TypeError(
                f"Configuration key must be a string, got {type(key).__name__}."
            )

        # strip() removes accidental surrounding spaces/tabs/newlines.
        # casefold() handles ASCII and Unicode case matching (e.g. "ß" -> "ss").
        normalized = key.strip().casefold()
        if not normalized:
            raise ValueError(
                "Configuration key cannot be empty or whitespace-only."
            )

        return normalized

    def set(self, key: str, value: Any) -> None:
        """Add a new key or update the value of an existing key."""
        normalized_key = self._normalize_key(key)
        # Store a deep copy so changing a list/dict outside cannot alter stored data.
        # Copying before assignment also leaves old data safe if deepcopy fails.
        self._store[normalized_key] = deepcopy(value)

    def get(self, key: str, default: Any = None) -> Any:
        """Return the value for a key, or default (None) if the key is missing."""
        normalized_key = self._normalize_key(key)
        if normalized_key in self._store:
            # Return a deep copy so callers cannot mutate internal state.
            return deepcopy(self._store[normalized_key])
        # Return default directly so sentinel checks (`is sentinel`) work.
        return default

    def remove(self, key: str) -> bool:
        """Remove a key if it exists. Return True if removed, False if missing."""
        normalized_key = self._normalize_key(key)
        # Use `in` + `del` (not pop with None) so keys storing None work cleanly.
        if normalized_key in self._store:
            del self._store[normalized_key]
            return True
        return False

    def contains(self, key: str) -> bool:
        """Return True if the key exists (even if its value is None, False, or 0)."""
        normalized_key = self._normalize_key(key)
        return normalized_key in self._store
