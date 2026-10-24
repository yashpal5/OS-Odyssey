"""Run store and activity log (FR-10).

* Recent full results are kept in memory (bounded) for replay and export.
* Every run attempt (success or failure) is appended as one JSON line to
  ``<data dir>/activity/activity.jsonl`` with concise metadata only.

The data directory defaults to ``<repo>/data`` and can be overridden with the
``ODYSSEY_DATA_DIR`` environment variable (used by the test-suite).
"""

from __future__ import annotations

import json
import os
import threading
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..core.errors import NotFoundError
from ..core.limits import RUN_STORE_CAPACITY

_REPO_ROOT = Path(__file__).resolve().parents[3]


def data_dir() -> Path:
    return Path(os.environ.get("ODYSSEY_DATA_DIR", _REPO_ROOT / "data"))


def _activity_file() -> Path:
    return data_dir() / "activity" / "activity.jsonl"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _brief(summary: dict[str, Any]) -> dict[str, Any]:
    """Keep scalar fields only so the activity log stays small."""
    return {k: v for k, v in summary.items() if not isinstance(v, (list, dict))}


class RunStore:
    def __init__(self, capacity: int = RUN_STORE_CAPACITY):
        self._runs: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._meta: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._capacity = capacity
        self._lock = threading.Lock()

    def save(self, result: dict[str, Any], elapsed_ms: float, source: str) -> dict[str, Any]:
        meta = {
            "timestamp": _now(),
            "run_id": result["run_id"],
            "module": result["module"],
            "algorithm": result["algorithm"],
            "input_summary": _brief(result.get("input_summary", {})),
            "status": "success",
            "elapsed_ms": round(elapsed_ms, 3),
            "source": source,
        }
        with self._lock:
            self._runs[result["run_id"]] = result
            self._meta[result["run_id"]] = meta
            while len(self._runs) > self._capacity:
                old, _ = self._runs.popitem(last=False)
                self._meta.pop(old, None)
        self._append(meta)
        return meta

    def record_failure(
        self, module: str, algorithm: str | None, error_code: str, elapsed_ms: float, source: str
    ) -> None:
        self._append(
            {
                "timestamp": _now(),
                "run_id": None,
                "module": module,
                "algorithm": algorithm,
                "status": "failure",
                "error_code": error_code,
                "elapsed_ms": round(elapsed_ms, 3),
                "source": source,
            }
        )

    def get(self, run_id: str) -> dict[str, Any]:
        with self._lock:
            result = self._runs.get(run_id)
        if result is None:
            raise NotFoundError(f"Run '{run_id}' was not found. Recent runs are kept in memory only.")
        return result

    def recent(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            items = list(self._meta.values())
        return list(reversed(items))[:limit]

    def clear(self) -> None:
        with self._lock:
            self._runs.clear()
            self._meta.clear()

    @staticmethod
    def _append(entry: dict[str, Any]) -> None:
        try:
            path = _activity_file()
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
        except OSError:
            # Logging must never break a simulation.
            pass


store = RunStore()
