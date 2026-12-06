import time
from typing import Any


class TTLCache:
    def __init__(self, default_ttl: int = 600) -> None:
        self._default_ttl = default_ttl
        self._storage: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        item = self._storage.get(key)
        if item is None:
            return None

        expires_at, value = item
        if time.monotonic() > expires_at:
            self._storage.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        expires_at = time.monotonic() + (ttl if ttl is not None else self._default_ttl)
        self._storage[key] = (expires_at, value)

    def clear(self) -> None:
        self._storage.clear()