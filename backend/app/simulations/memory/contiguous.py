"""Contiguous memory allocation simulator (FR-03, Technical Design §7).

Implements:
- First Fit: allocate the first hole that is big enough.
- Best Fit: allocate the smallest hole that is big enough.
- Worst Fit: allocate the largest hole that is big enough.

Tracks external fragmentation and remaining block capacities.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal

from ...core.errors import DomainConstraintError, InputLimitExceededError, detail
from ...core.events import EventLog
from ...core.limits import MAX_EVENTS, MEM_MAX_BLOCKS, MEM_MAX_PROCESSES, MEM_MAX_SIZE
from ...core.metrics import mean, ratio
from ...core.results import SimulationResult

MODULE = "memory_allocation"

AllocationAlgorithm = Literal["first_fit", "best_fit", "worst_fit"]
ALLOCATION_ALGORITHMS: tuple[str, ...] = ("first_fit", "best_fit", "worst_fit")
ALLOCATION_LABELS = {
    "first_fit": "First Fit",
    "best_fit": "Best Fit",
    "worst_fit": "Worst Fit",
}

_ALGO_NOTES = {
    "first_fit": ["Allocates the first hole that is large enough searching from the start of memory."],
    "best_fit": [
        "Allocates the smallest hole that is big enough, leaving behind the smallest residual hole."
    ],
    "worst_fit": [
        "Allocates the largest hole that is big enough, leaving behind the largest residual hole."
    ],
}


@dataclass(frozen=True)
class Block:
    block_id: str
    size: int


@dataclass(frozen=True)
class MemoryProcess:
    pid: str
    size: int


@dataclass(frozen=True)
class MemoryAllocationConfig:
    algorithm: str


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def validate_allocation(
    blocks: Sequence[Block], processes: Sequence[MemoryProcess], config: MemoryAllocationConfig
) -> None:
    if config.algorithm not in ALLOCATION_ALGORITHMS:
        raise DomainConstraintError(
            f"Unknown allocation algorithm '{config.algorithm}'.",
            [detail("algorithm", "unknown_algorithm")],
        )
    if not blocks:
        raise DomainConstraintError(
            "At least one memory block is required.", [detail("blocks", "must_not_be_empty")]
        )
    if not processes:
        raise DomainConstraintError(
            "At least one process request is required.", [detail("processes", "must_not_be_empty")]
        )
    if len(blocks) > MEM_MAX_BLOCKS:
        raise InputLimitExceededError(
            f"At most {MEM_MAX_BLOCKS} blocks are supported.",
            [detail("blocks", "too_many_items")],
        )
    if len(processes) > MEM_MAX_PROCESSES:
        raise InputLimitExceededError(
            f"At most {MEM_MAX_PROCESSES} processes are supported.",
            [detail("processes", "too_many_items")],
        )

    issues: list[dict[str, str]] = []
    seen_bids: set[str] = set()
    for idx, b in enumerate(blocks):
        base = f"blocks.{idx}"
        if not b.block_id:
            issues.append(detail(f"{base}.block_id", "must_not_be_empty"))
        elif b.block_id in seen_bids:
            issues.append(detail(f"{base}.block_id", "duplicate_block_id"))
        seen_bids.add(b.block_id)
        if not _is_int(b.size) or not 0 < b.size <= MEM_MAX_SIZE:
            issues.append(detail(f"{base}.size", f"must_be_between_1_and_{MEM_MAX_SIZE}"))

    seen_pids: set[str] = set()
    for idx, p in enumerate(processes):
        base = f"processes.{idx}"
        if not p.pid:
            issues.append(detail(f"{base}.pid", "must_not_be_empty"))
        elif p.pid in seen_pids:
            issues.append(detail(f"{base}.pid", "duplicate_pid"))
        seen_pids.add(p.pid)
        if not _is_int(p.size) or not 0 < p.size <= MEM_MAX_SIZE:
            issues.append(detail(f"{base}.size", f"must_be_between_1_and_{MEM_MAX_SIZE}"))

    if issues:
        first = issues[0]
        raise DomainConstraintError(
            f"Invalid memory allocation workload: {first['field']} {first['issue'].replace('_', ' ')}.",
            issues,
        )


def simulate_allocation(
    blocks: Sequence[Block],
    processes: Sequence[MemoryProcess],
    config: MemoryAllocationConfig,
    *,
    max_events: int = MAX_EVENTS,
) -> SimulationResult:
    validate_allocation(blocks, config=config, processes=processes)

    algo = config.algorithm
    log = EventLog(max_events)

    # Working copy of block states: block_id, initial_size, remaining_size, allocations
    current_blocks = [
        {
            "block_id": b.block_id,
            "initial_size": b.size,
            "remaining_size": b.size,
            "allocations": [],  # list of {pid, size}
        }
        for b in blocks
    ]

    assignments: list[dict[str, Any]] = []
    allocated_count = 0

    log.emit(
        "SIMULATION_INITIALIZED",
        f"Memory initialized with {len(blocks)} blocks ({sum(b.size for b in blocks)} total units).",
        total_memory=sum(b.size for b in blocks),
        block_count=len(blocks),
    )

    for p in processes:
        # Find candidate blocks where remaining_size >= p.size
        candidates = [
            (idx, blk) for idx, blk in enumerate(current_blocks) if blk["remaining_size"] >= p.size
        ]

        chosen_idx: int | None = None
        if candidates:
            if algo == "first_fit":
                chosen_idx = candidates[0][0]
            elif algo == "best_fit":
                # Smallest remaining size that fits; tie-break by original order
                chosen_idx = min(candidates, key=lambda c: (c[1]["remaining_size"], c[0]))[0]
            elif algo == "worst_fit":
                # Largest remaining size that fits; tie-break by original order
                chosen_idx = max(candidates, key=lambda c: (c[1]["remaining_size"], -c[0]))[0]

        if chosen_idx is not None:
            blk = current_blocks[chosen_idx]
            old_rem = blk["remaining_size"]
            blk["remaining_size"] -= p.size
            blk["allocations"].append({"pid": p.pid, "size": p.size})
            allocated_count += 1

            assignments.append(
                {
                    "pid": p.pid,
                    "process_size": p.size,
                    "allocated": True,
                    "block_id": blk["block_id"],
                    "remaining_block_size": blk["remaining_size"],
                }
            )

            log.emit(
                "PROCESS_ALLOCATED",
                f"{p.pid} (size {p.size}) allocated in block {blk['block_id']}. Remaining capacity: {blk['remaining_size']}.",
                entity_id=p.pid,
                block_id=blk["block_id"],
                process_size=p.size,
                old_remaining=old_rem,
                new_remaining=blk["remaining_size"],
            )
        else:
            assignments.append(
                {
                    "pid": p.pid,
                    "process_size": p.size,
                    "allocated": False,
                    "block_id": None,
                    "remaining_block_size": None,
                }
            )
            total_free = sum(b["remaining_size"] for b in current_blocks)
            reason = (
                "external_fragmentation"
                if total_free >= p.size
                else "insufficient_total_memory"
            )
            msg = (
                f"{p.pid} (size {p.size}) could not be allocated. Total free memory is {total_free}, but no contiguous hole is large enough."
                if reason == "external_fragmentation"
                else f"{p.pid} (size {p.size}) could not be allocated. Total free memory is {total_free}."
            )
            log.emit(
                "ALLOCATION_FAILED",
                msg,
                entity_id=p.pid,
                process_size=p.size,
                total_free=total_free,
                reason=reason,
            )

    # Compute metrics
    total_mem = sum(b.size for b in blocks)
    total_allocated = sum(
        sum(item["size"] for item in blk["allocations"]) for blk in current_blocks
    )
    total_free = total_mem - total_allocated
    unallocated_pids = [a["pid"] for a in assignments if not a["allocated"]]

    # External fragmentation check: sum of free memory across blocks when unallocated processes exist
    external_fragmentation = total_free if unallocated_pids else 0

    metrics = {
        "total_memory": total_mem,
        "total_allocated": total_allocated,
        "total_free": total_free,
        "memory_utilization": ratio(total_allocated, total_mem),
        "processes_requested": len(processes),
        "processes_allocated": allocated_count,
        "processes_failed": len(unallocated_pids),
        "allocation_success_rate": ratio(allocated_count, len(processes)),
        "external_fragmentation": external_fragmentation,
        "unallocated_processes": unallocated_pids,
    }

    log.emit(
        "SIMULATION_COMPLETED",
        f"Allocation complete. {allocated_count}/{len(processes)} processes allocated ({metrics['memory_utilization']*100:.1f}% memory utilized).",
        metrics=metrics,
    )

    return SimulationResult(
        module=MODULE,
        algorithm=algo,
        input_summary={
            "block_count": len(blocks),
            "process_count": len(processes),
            "blocks": [{"block_id": b.block_id, "size": b.size} for b in blocks],
            "processes": [{"pid": p.pid, "size": p.size} for p in processes],
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={
            "blocks": current_blocks,
            "assignments": assignments,
        },
        notes=_ALGO_NOTES[algo]
        + [
            "Contiguous allocation assigns each process to at most one block partition.",
            "Remaining space in a block represents internal partition remainder.",
        ],
    )
