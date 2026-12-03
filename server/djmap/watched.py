"""A JSON file another step writes, read only here and re-read whenever it changes."""

from __future__ import annotations

import json
import threading
from pathlib import Path


class JsonFile:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._key: tuple[int, int] | None = None
        self._data = None
        self._lock = threading.Lock()

    def get(self):
        try:
            st = self.path.stat()
        except FileNotFoundError:
            return None
        key = (st.st_mtime_ns, st.st_size)
        with self._lock:
            if key != self._key:
                try:
                    self._data = json.loads(self.path.read_text(encoding="utf-8"))
                    self._key = key
                except (json.JSONDecodeError, UnicodeDecodeError):
                    pass  # caught mid-write: keep the last good copy, try again next call
            return self._data
