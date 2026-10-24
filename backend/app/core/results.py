"""Common simulation result contract (Technical Design §3.1, API spec §2)."""

from __future__ import annotations

import secrets
from dataclasses import dataclass, field
from typing import Any

from .limits import SCHEMA_VERSION


def new_run_id() -> str:
    return f"run_{secrets.token_hex(6)}"


@dataclass
class SimulationResult:
    module: str
    algorithm: str
    input_summary: dict[str, Any]
    events: list[dict[str, Any]]
    metrics: dict[str, Any]
    final_state: dict[str, Any]
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    run_id: str = field(default_factory=new_run_id)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "run_id": self.run_id,
            "module": self.module,
            "algorithm": self.algorithm,
            "input_summary": self.input_summary,
            "events": self.events,
            "metrics": self.metrics,
            "final_state": self.final_state,
            "warnings": self.warnings,
            "notes": self.notes,
        }
