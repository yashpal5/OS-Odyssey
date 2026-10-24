"""Common event envelope and replayable event log (Technical Design §3.2).

Every simulation emits a sequence of events. ``seq`` increases monotonically;
``time`` is model time where applicable. The event log is the single source for
UI replay, explanations and evidence.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .errors import InputLimitExceededError
from .limits import MAX_EVENTS


@dataclass(frozen=True)
class SimulationEvent:
    seq: int
    time: int | float | None
    type: str
    entity_id: str | None
    message: str
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EventLog:
    """Append-only event log with a hard size cap."""

    def __init__(self, max_events: int = MAX_EVENTS):
        self._events: list[SimulationEvent] = []
        self._max = max_events

    def emit(
        self,
        type: str,
        message: str,
        *,
        time: int | float | None = None,
        entity_id: str | None = None,
        **payload: Any,
    ) -> SimulationEvent:
        if len(self._events) >= self._max:
            raise InputLimitExceededError(
                f"Simulation exceeded the event limit of {self._max}; reduce the workload size."
            )
        event = SimulationEvent(
            seq=len(self._events) + 1,
            time=time,
            type=type,
            entity_id=entity_id,
            message=message,
            payload=payload,
        )
        self._events.append(event)
        return event

    def __len__(self) -> int:
        return len(self._events)

    def to_list(self) -> list[dict[str, Any]]:
        return [e.to_dict() for e in self._events]
