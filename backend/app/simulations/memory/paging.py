"""Page replacement simulator (FR-03, Technical Design §7).

Implements:
- FIFO: First-In, First-Out page replacement.
- LRU: Least Recently Used page replacement.
- Optimal: Evicts the page that will not be used for the longest period in the future.
  (Theoretical baseline for offline comparison).

Emits discrete frame-by-frame events, page hits, page faults, and victim selection.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal

from ...core.errors import DomainConstraintError, InputLimitExceededError, detail
from ...core.events import EventLog
from ...core.limits import MAX_EVENTS, PAGE_MAX_FRAMES, PAGE_MAX_REFERENCES
from ...core.metrics import ratio
from ...core.results import SimulationResult

MODULE = "page_replacement"

PageAlgorithm = Literal["fifo", "lru", "optimal"]
PAGE_ALGORITHMS: tuple[str, ...] = ("fifo", "lru", "optimal")
PAGE_ALGORITHM_LABELS = {
    "fifo": "First-In, First-Out (FIFO)",
    "lru": "Least Recently Used (LRU)",
    "optimal": "Optimal (MIN / Belady's)",
}

_PAGE_NOTES = {
    "fifo": [
        "Replaces the oldest page loaded into memory.",
        "Can suffer from Belady's anomaly (more frames may result in more page faults).",
    ],
    "lru": [
        "Replaces the page that has not been referenced for the longest period of time.",
        "A stack algorithm; immune to Belady's anomaly.",
    ],
    "optimal": [
        "Replaces the page that will not be referenced for the longest duration in the future.",
        "Optimal is an offline theoretical baseline requiring future knowledge; it cannot be implemented as a general online OS policy.",
    ],
}


@dataclass(frozen=True)
class PageReplacementConfig:
    algorithm: str
    frame_count: int


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def validate_paging(
    reference_string: Sequence[int | str], config: PageReplacementConfig
) -> None:
    if config.algorithm not in PAGE_ALGORITHMS:
        raise DomainConstraintError(
            f"Unknown page replacement algorithm '{config.algorithm}'.",
            [detail("algorithm", "unknown_algorithm")],
        )
    if not _is_int(config.frame_count) or config.frame_count <= 0 or config.frame_count > PAGE_MAX_FRAMES:
        raise DomainConstraintError(
            f"Frame count must be a positive integer between 1 and {PAGE_MAX_FRAMES}.",
            [detail("frame_count", f"must_be_between_1_and_{PAGE_MAX_FRAMES}")],
        )
    if not reference_string:
        raise DomainConstraintError(
            "Reference string must not be empty.",
            [detail("reference_string", "must_not_be_empty")],
        )
    if len(reference_string) > PAGE_MAX_REFERENCES:
        raise InputLimitExceededError(
            f"Reference string length exceeds limit of {PAGE_MAX_REFERENCES}.",
            [detail("reference_string", "too_many_items")],
        )

    for idx, page in enumerate(reference_string):
        if not (isinstance(page, (int, str)) and str(page).strip() != ""):
            raise DomainConstraintError(
                f"Invalid page reference at position {idx}.",
                [detail(f"reference_string.{idx}", "invalid_page_identifier")],
            )


def simulate_page_replacement(
    reference_string: Sequence[int | str],
    config: PageReplacementConfig,
    *,
    max_events: int = MAX_EVENTS,
) -> SimulationResult:
    validate_paging(reference_string, config)

    algo = config.algorithm
    num_frames = config.frame_count
    refs = [str(r).strip() for r in reference_string]
    log = EventLog(max_events)

    frames: list[str] = []  # Current pages resident in frames (size <= num_frames)
    # Metadata for tracking replacement
    arrival_order: list[str] = []  # for FIFO: order loaded
    last_used: dict[str, int] = {}  # for LRU: page -> last reference index

    step_records: list[dict[str, Any]] = []
    page_faults = 0
    page_hits = 0

    log.emit(
        "SIMULATION_INITIALIZED",
        f"Paging simulation started with {num_frames} frames on a reference sequence of {len(refs)} accesses.",
        frame_count=num_frames,
        reference_count=len(refs),
    )

    for step, page in enumerate(refs):
        hit = page in frames
        victim: str | None = None

        if hit:
            page_hits += 1
            last_used[page] = step
            msg = f"Step {step}: Reference to page '{page}' is a HIT. Resident frames: [{', '.join(frames)}]."
            log.emit(
                "PAGE_HIT",
                msg,
                time=step,
                entity_id=page,
                frames=list(frames),
                victim=None,
            )
        else:
            page_faults += 1
            if len(frames) < num_frames:
                # Free frame available
                frames.append(page)
                arrival_order.append(page)
                last_used[page] = step
                msg = f"Step {step}: Reference to page '{page}' is a FAULT. Loaded into free frame. Frames: [{', '.join(frames)}]."
            else:
                # Must select a victim to evict
                if algo == "fifo":
                    victim = arrival_order.pop(0)
                    victim_idx = frames.index(victim)
                    frames[victim_idx] = page
                    arrival_order.append(page)
                elif algo == "lru":
                    # Page with smallest last_used step
                    victim = min(frames, key=lambda p: last_used[p])
                    victim_idx = frames.index(victim)
                    frames[victim_idx] = page
                elif algo == "optimal":
                    # Page with next use farthest in the future (or never used again)
                    def next_use(p: str) -> int:
                        try:
                            return refs.index(p, step + 1)
                        except ValueError:
                            return float("inf")  # type: ignore

                    victim = max(frames, key=next_use)
                    victim_idx = frames.index(victim)
                    frames[victim_idx] = page

                last_used[page] = step
                msg = f"Step {step}: Reference to page '{page}' is a FAULT. Evicted victim '{victim}'. Frames: [{', '.join(frames)}]."

            log.emit(
                "PAGE_FAULT",
                msg,
                time=step,
                entity_id=page,
                frames=list(frames),
                victim=victim,
            )

        step_records.append(
            {
                "step": step,
                "page": page,
                "status": "HIT" if hit else "FAULT",
                "victim": victim,
                "frames": list(frames),
            }
        )

    fault_rate = ratio(page_faults, len(refs))
    hit_rate = ratio(page_hits, len(refs))

    metrics = {
        "reference_count": len(refs),
        "frame_count": num_frames,
        "page_faults": page_faults,
        "page_hits": page_hits,
        "fault_rate": fault_rate,
        "hit_rate": hit_rate,
        "final_frames": list(frames),
    }

    log.emit(
        "SIMULATION_COMPLETED",
        f"Completed {len(refs)} references. Total faults: {page_faults} ({fault_rate*100:.1f}%), Total hits: {page_hits} ({hit_rate*100:.1f}%).",
        metrics=metrics,
    )

    return SimulationResult(
        module=MODULE,
        algorithm=algo,
        input_summary={
            "algorithm": algo,
            "frame_count": num_frames,
            "reference_string": refs,
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={
            "steps": step_records,
            "final_frames": list(frames),
        },
        notes=_PAGE_NOTES[algo]
        + [
            "Every memory reference results in either a Page Hit or a Page Fault.",
            "Frames array displays resident pages at the conclusion of each reference step.",
        ],
    )
