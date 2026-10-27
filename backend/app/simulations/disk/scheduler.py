"""Disk scheduling simulator (FR-06, Technical Design §7).

Algorithms: FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK.

Documented conventions (tested)
-------------------------------
* Cylinders are integers in ``[disk_min, disk_max]``; every request is serviced
  exactly once (duplicates are serviced separately at zero extra movement).
* ``direction`` is ``"up"`` (towards disk_max) or ``"down"``; required for the
  SCAN family, ignored by FCFS/SSTF.
* SSTF: ties on distance go to the lower track, then to earlier input order.
* SCAN: travels to the disk end in the current direction **only if requests
  remain on the other side**; otherwise it stops at the last request.
* C-SCAN: services in the current direction, travels to the end, jumps to the
  opposite end and continues in the same direction. The jump is counted in
  total head movement when ``count_wraparound`` is true (default).
* LOOK: reverses at the last request in the current direction.
* C-LOOK: services to the furthest request in the current direction, jumps to
  the furthest pending request at the other side (counted when
  ``count_wraparound``) and continues in the same direction.
* Lower movement on a synthetic workload does not imply better real-device
  performance (rotational latency, SSDs and device queues are not modelled).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from ...core.errors import DomainConstraintError, InputLimitExceededError, detail
from ...core.events import EventLog
from ...core.limits import DISK_MAX_REQUESTS, DISK_MAX_TRACK, MAX_EVENTS
from ...core.metrics import ratio
from ...core.results import SimulationResult

MODULE = "disk_scheduling"

DISK_ALGORITHMS: tuple[str, ...] = ("fcfs", "sstf", "scan", "c_scan", "look", "c_look")
DIRECTIONAL = frozenset({"scan", "c_scan", "look", "c_look"})
DISK_ALGORITHM_LABELS = {
    "fcfs": "FCFS",
    "sstf": "SSTF (Shortest Seek Time First)",
    "scan": "SCAN (Elevator)",
    "c_scan": "C-SCAN (Circular SCAN)",
    "look": "LOOK",
    "c_look": "C-LOOK",
}

_NOTES = {
    "fcfs": ["Requests are serviced strictly in arrival (input) order."],
    "sstf": [
        "The closest pending request is serviced next; ties go to the lower track.",
        "SSTF can starve requests far from the head.",
    ],
    "scan": [
        "The head sweeps in the current direction, reaching the disk end only if requests remain behind it, then reverses.",
    ],
    "c_scan": [
        "The head sweeps one way to the disk end, jumps to the opposite end and sweeps the same way again.",
    ],
    "look": ["Like SCAN, but the head reverses at the last request instead of the disk end."],
    "c_look": ["Like C-SCAN, but the head only travels as far as the last request before jumping."],
}


@dataclass(frozen=True)
class DiskConfig:
    algorithm: str
    head: int
    disk_min: int = 0
    disk_max: int = 199
    direction: str | None = None
    count_wraparound: bool = True


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def validate(requests: Sequence[int], config: DiskConfig) -> None:
    if config.algorithm not in DISK_ALGORITHMS:
        raise DomainConstraintError(
            f"Unknown disk scheduling algorithm '{config.algorithm}'.",
            [detail("algorithm", "unknown_algorithm")],
        )
    if not requests:
        raise DomainConstraintError("At least one request is required.", [detail("requests", "must_not_be_empty")])
    if len(requests) > DISK_MAX_REQUESTS:
        raise InputLimitExceededError(
            f"At most {DISK_MAX_REQUESTS} requests are supported.", [detail("requests", "too_many_items")]
        )
    issues: list[dict[str, str]] = []
    for name in ("disk_min", "disk_max", "head"):
        v = getattr(config, name)
        if not _is_int(v) or not 0 <= v <= DISK_MAX_TRACK:
            issues.append(detail(name, f"must_be_between_0_and_{DISK_MAX_TRACK}"))
    if not issues and config.disk_min >= config.disk_max:
        issues.append(detail("disk_max", "must_be_greater_than_disk_min"))
    if not issues and not config.disk_min <= config.head <= config.disk_max:
        issues.append(detail("head", "out_of_disk_range"))
    if not issues:
        for i, r in enumerate(requests):
            if not _is_int(r) or not config.disk_min <= r <= config.disk_max:
                issues.append(detail(f"requests.{i}", "out_of_disk_range"))
    if config.algorithm in DIRECTIONAL and config.direction not in ("up", "down"):
        issues.append(detail("direction", "required_up_or_down_for_directional_algorithms"))
    if config.direction is not None and config.direction not in ("up", "down"):
        issues.append(detail("direction", "must_be_up_or_down"))
    if issues:
        first = issues[0]
        raise DomainConstraintError(
            f"Invalid disk workload: {first['field']} {first['issue'].replace('_', ' ')}.", issues
        )


def simulate(requests: Sequence[int], config: DiskConfig, *, max_events: int = MAX_EVENTS) -> SimulationResult:
    validate(requests, config)
    algo = config.algorithm
    reqs = list(requests)
    pending = list(range(len(reqs)))  # indices into reqs, input order
    log = EventLog(max_events)

    head = config.head
    path: list[int] = [head]
    service_order: list[dict[str, Any]] = []
    total = 0
    direction_changes = 0
    wraps = 0
    direction = config.direction or "up"

    log.emit(
        "SIMULATION_INITIALIZED",
        f"Head starts at track {head} on a disk of tracks {config.disk_min}-{config.disk_max}"
        + (f", moving {direction}." if algo in DIRECTIONAL else "."),
        time=0,
        head=head,
        pending=[reqs[i] for i in pending],
    )

    def move_to(track: int, *, kind: str, counted: bool = True, index: int | None = None) -> None:
        nonlocal head, total
        dist = abs(track - head)
        if counted:
            total += dist
        step = len(service_order) + 1
        if kind == "service":
            assert index is not None
            pending.remove(index)
            service_order.append({"step": step, "track": track, "from": head, "distance": dist,
                                  "cumulative": total, "request_index": index})
            log.emit(
                "REQUEST_SERVICED",
                f"Head moves {head} → {track} ({dist} tracks) and services request {track}. Total so far: {total}.",
                time=len(service_order),
                entity_id=str(track),
                **{"from": head, "to": track, "distance": dist, "cumulative": total,
                   "pending": [reqs[i] for i in pending]},
            )
        elif kind == "endpoint":
            log.emit(
                "ENDPOINT_REACHED",
                f"Head travels {head} → {track} ({dist} tracks) to the disk end before reversing/jumping.",
                time=len(service_order),
                **{"from": head, "to": track, "distance": dist, "cumulative": total},
            )
        elif kind == "jump":
            log.emit(
                "WRAPAROUND_JUMP",
                f"Head jumps {head} → {track} ({dist} tracks"
                + ("" if counted else ", not counted") + ") to continue in the same direction.",
                time=len(service_order),
                **{"from": head, "to": track, "distance": dist, "counted": counted, "cumulative": total},
            )
        head = track
        path.append(track)

    def ahead(dirn: str) -> list[int]:
        if dirn == "up":
            return sorted((i for i in pending if reqs[i] >= head), key=lambda i: (reqs[i], i))
        return sorted((i for i in pending if reqs[i] <= head), key=lambda i: (-reqs[i], i))

    if algo == "fcfs":
        for i in list(pending):
            move_to(reqs[i], kind="service", index=i)

    elif algo == "sstf":
        while pending:
            i = min(pending, key=lambda j: (abs(reqs[j] - head), reqs[j], j))
            move_to(reqs[i], kind="service", index=i)

    elif algo in ("scan", "look"):
        for i in ahead(direction):
            move_to(reqs[i], kind="service", index=i)
        if pending:
            if algo == "scan":
                end = config.disk_max if direction == "up" else config.disk_min
                if head != end:
                    move_to(end, kind="endpoint")
            direction = "down" if direction == "up" else "up"
            direction_changes += 1
            log.emit("DIRECTION_REVERSED", f"Head reverses and now moves {direction}.",
                     time=len(service_order), direction=direction)
            for i in ahead(direction):
                move_to(reqs[i], kind="service", index=i)

    elif algo in ("c_scan", "c_look"):
        for i in ahead(direction):
            move_to(reqs[i], kind="service", index=i)
        if pending:
            if algo == "c_scan":
                end = config.disk_max if direction == "up" else config.disk_min
                start = config.disk_min if direction == "up" else config.disk_max
                if head != end:
                    move_to(end, kind="endpoint")
                move_to(start, kind="jump", counted=config.count_wraparound)
            else:
                far = min(reqs[i] for i in pending) if direction == "up" else max(reqs[i] for i in pending)
                move_to(far, kind="jump", counted=config.count_wraparound)
            wraps += 1
            for i in ahead(direction):
                move_to(reqs[i], kind="service", index=i)

    assert not pending, "every request must be serviced exactly once"

    n = len(reqs)
    metrics = {
        "total_head_movement": total,
        "average_seek_distance": ratio(total, n),
        "request_count": n,
        "service_order": [s["track"] for s in service_order],
        "direction_changes": direction_changes,
        "wraparounds": wraps,
        "max_single_seek": max((s["distance"] for s in service_order), default=0),
    }
    log.emit(
        "SIMULATION_COMPLETED",
        f"All {n} requests serviced. Total head movement: {total} tracks "
        f"(average {metrics['average_seek_distance']} per request).",
        time=len(service_order),
        total_head_movement=total,
    )

    return SimulationResult(
        module=MODULE,
        algorithm=algo,
        input_summary={
            "head": config.head,
            "disk_min": config.disk_min,
            "disk_max": config.disk_max,
            "direction": config.direction if algo in DIRECTIONAL else None,
            "count_wraparound": config.count_wraparound,
            "request_count": n,
            "requests": reqs,
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={"path": path, "service_steps": service_order, "final_head": head},
        notes=_NOTES[algo]
        + [
            "Head movement is the sum of absolute differences between consecutive head positions.",
            "Lower movement on a synthetic workload does not guarantee better real-device performance.",
        ],
    )
