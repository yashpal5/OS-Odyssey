"""Deadlock Management simulator (FR-04, Technical Design §7).

Implements:
1. Banker's Algorithm (Deadlock Avoidance & Safety Check):
   - Computes Need = Maximum - Allocation.
   - Traces Work vector updates and Finish vector transitions.
   - Returns safe sequence or explains why no safe sequence exists.
2. Deadlock Detection:
   - Evaluates current system state (Allocation, Request, Available).
   - Identifies deadlocked processes vs processes that can finish.
   - Conceptually distinct from Banker's Avoidance (uses Request rather than Max claims).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from ...core.errors import DomainConstraintError, InputLimitExceededError, detail
from ...core.events import EventLog
from ...core.limits import (
    DEADLOCK_MAX_INSTANCES,
    DEADLOCK_MAX_PROCESSES,
    DEADLOCK_MAX_RESOURCES,
    MAX_EVENTS,
)
from ...core.results import SimulationResult

MODULE = "deadlock_management"


@dataclass(frozen=True)
class DeadlockState:
    process_ids: Sequence[str]
    resource_types: Sequence[str]
    available: Sequence[int]
    allocation: Sequence[Sequence[int]]
    maximum: Sequence[Sequence[int]] | None = None  # Required for Banker's
    request: Sequence[Sequence[int]] | None = None  # Required for Detection


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def validate_matrix(
    name: str,
    matrix: Sequence[Sequence[int]],
    expected_rows: int,
    expected_cols: int,
) -> None:
    if len(matrix) != expected_rows:
        raise DomainConstraintError(
            f"Matrix '{name}' must have {expected_rows} rows (one per process), got {len(matrix)}.",
            [detail(name, "row_dimension_mismatch")],
        )
    for r_idx, row in enumerate(matrix):
        if len(row) != expected_cols:
            raise DomainConstraintError(
                f"Matrix '{name}' row {r_idx} must have {expected_cols} columns (one per resource), got {len(row)}.",
                [detail(f"{name}.{r_idx}", "column_dimension_mismatch")],
            )
        for c_idx, val in enumerate(row):
            if not _is_int(val) or val < 0 or val > DEADLOCK_MAX_INSTANCES:
                raise DomainConstraintError(
                    f"Matrix '{name}[{r_idx}][{c_idx}]' must be a non-negative integer <= {DEADLOCK_MAX_INSTANCES}.",
                    [detail(f"{name}.{r_idx}.{c_idx}", "invalid_matrix_entry")],
                )


def validate_deadlock_input(state: DeadlockState, mode: str) -> None:
    p_len = len(state.process_ids)
    r_len = len(state.resource_types)

    if p_len == 0:
        raise DomainConstraintError(
            "At least one process is required.", [detail("process_ids", "must_not_be_empty")]
        )
    if r_len == 0:
        raise DomainConstraintError(
            "At least one resource type is required.",
            [detail("resource_types", "must_not_be_empty")],
        )

    if p_len > DEADLOCK_MAX_PROCESSES:
        raise InputLimitExceededError(
            f"At most {DEADLOCK_MAX_PROCESSES} processes supported.",
            [detail("process_ids", "too_many_items")],
        )
    if r_len > DEADLOCK_MAX_RESOURCES:
        raise InputLimitExceededError(
            f"At most {DEADLOCK_MAX_RESOURCES} resource types supported.",
            [detail("resource_types", "too_many_items")],
        )

    # Check unique IDs
    if len(set(state.process_ids)) != p_len:
        raise DomainConstraintError(
            "Duplicate process identifiers detected.", [detail("process_ids", "duplicate_pid")]
        )
    if len(set(state.resource_types)) != r_len:
        raise DomainConstraintError(
            "Duplicate resource types detected.",
            [detail("resource_types", "duplicate_resource_type")],
        )

    # Check Available vector
    if len(state.available) != r_len:
        raise DomainConstraintError(
            f"Available vector length ({len(state.available)}) must match resource count ({r_len}).",
            [detail("available", "dimension_mismatch")],
        )
    for idx, val in enumerate(state.available):
        if not _is_int(val) or val < 0 or val > DEADLOCK_MAX_INSTANCES:
            raise DomainConstraintError(
                f"Available resource '{state.resource_types[idx]}' must be a non-negative integer <= {DEADLOCK_MAX_INSTANCES}.",
                [detail(f"available.{idx}", "invalid_available_entry")],
            )

    # Check Allocation matrix
    validate_matrix("allocation", state.allocation, p_len, r_len)

    if mode == "safety":
        if state.maximum is None:
            raise DomainConstraintError(
                "Maximum demand matrix is required for Banker's safety algorithm.",
                [detail("maximum", "required_field")],
            )
        validate_matrix("maximum", state.maximum, p_len, r_len)

        # Invariant check: Allocation[i][j] <= Maximum[i][j]
        for p_idx in range(p_len):
            for r_idx in range(r_len):
                if state.allocation[p_idx][r_idx] > state.maximum[p_idx][r_idx]:
                    raise DomainConstraintError(
                        f"Allocation exceeds Maximum claim for process '{state.process_ids[p_idx]}' on resource '{state.resource_types[r_idx]}'.",
                        [detail(f"allocation.{p_idx}.{r_idx}", "allocation_exceeds_maximum")],
                    )

    elif mode == "detection":
        if state.request is None:
            raise DomainConstraintError(
                "Request matrix is required for Deadlock Detection.",
                [detail("request", "required_field")],
            )
        validate_matrix("request", state.request, p_len, r_len)


def simulate_bankers_safety(
    state: DeadlockState, *, max_events: int = MAX_EVENTS
) -> SimulationResult:
    validate_deadlock_input(state, mode="safety")
    assert state.maximum is not None

    pids = list(state.process_ids)
    rtypes = list(state.resource_types)
    p_len = len(pids)
    r_len = len(rtypes)
    log = EventLog(max_events)

    # Calculate Need matrix = Maximum - Allocation
    need: list[list[int]] = [
        [state.maximum[p][r] - state.allocation[p][r] for r in range(r_len)]
        for p in range(p_len)
    ]

    work = list(state.available)
    finish = [False] * p_len
    safe_sequence: list[str] = []
    step_trace: list[dict[str, Any]] = []

    log.emit(
        "SIMULATION_INITIALIZED",
        f"Banker's Algorithm initialized for {p_len} processes and {r_len} resource types. Initial Available: {work}.",
        available=list(work),
        need=need,
    )

    step = 0
    while True:
        # Find an index i such that Finish[i] == False and Need[i] <= Work
        found = False
        for i in range(p_len):
            if not finish[i]:
                can_allocate = all(need[i][r] <= work[r] for r in range(r_len))
                if can_allocate:
                    found = True
                    step += 1
                    pid = pids[i]
                    old_work = list(work)
                    # Process finishes and returns allocated resources to Work
                    for r in range(r_len):
                        work[r] += state.allocation[i][r]
                    finish[i] = True
                    safe_sequence.append(pid)

                    step_info = {
                        "step": step,
                        "pid": pid,
                        "need": need[i],
                        "work_before": old_work,
                        "allocation": list(state.allocation[i]),
                        "work_after": list(work),
                        "finish_status": list(finish),
                    }
                    step_trace.append(step_info)

                    log.emit(
                        "PROCESS_EXECUTED",
                        f"Step {step}: Need of {pid} ({need[i]}) <= Work ({old_work}). {pid} completes and releases {state.allocation[i]}. New Work: {work}.",
                        time=step,
                        entity_id=pid,
                        **step_info,
                    )
                    break  # Restart loop to check all unfinished processes with new Work

        if not found:
            break

    is_safe = all(finish)
    if is_safe:
        log.emit(
            "SAFE_STATE_CONFIRMED",
            f"System is in a SAFE STATE. Complete safe sequence: <{' -> '.join(safe_sequence)}>.",
            safe_sequence=safe_sequence,
        )
    else:
        unfinished = [pids[i] for i in range(p_len) if not finish[i]]
        log.emit(
            "UNSAFE_STATE_DETECTED",
            f"System is in an UNSAFE STATE. No safe sequence found. Unfinished processes: {unfinished}.",
            unfinished=unfinished,
            final_work=work,
        )

    metrics = {
        "is_safe": is_safe,
        "safe_sequence": safe_sequence if is_safe else [],
        "unfinished_processes": [pids[i] for i in range(p_len) if not finish[i]],
        "process_count": p_len,
        "resource_count": r_len,
        "initial_available": list(state.available),
        "final_work": work,
    }

    return SimulationResult(
        module=MODULE,
        algorithm="bankers_safety",
        input_summary={
            "process_ids": pids,
            "resource_types": rtypes,
            "available": list(state.available),
            "allocation": [list(row) for row in state.allocation],
            "maximum": [list(row) for row in state.maximum],
            "need": need,
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={
            "is_safe": is_safe,
            "safe_sequence": safe_sequence if is_safe else [],
            "step_trace": step_trace,
            "need_matrix": need,
            "final_work": work,
            "finish_vector": finish,
        },
        notes=[
            "Need[i][j] = Maximum[i][j] - Allocation[i][j].",
            "An unsafe state is NOT synonymous with deadlock; an unsafe state simply means the OS cannot guarantee avoiding deadlock under worst-case maximum claims.",
            "Work begins as Available; upon completion of process Pi, Work = Work + Allocation[i].",
        ],
    )


def simulate_deadlock_detection(
    state: DeadlockState, *, max_events: int = MAX_EVENTS
) -> SimulationResult:
    validate_deadlock_input(state, mode="detection")
    assert state.request is not None

    pids = list(state.process_ids)
    rtypes = list(state.resource_types)
    p_len = len(pids)
    r_len = len(rtypes)
    log = EventLog(max_events)

    work = list(state.available)
    finish = [False] * p_len

    # For detection algorithm: if Allocation[i] == 0, Finish[i] = True initially
    for i in range(p_len):
        if all(state.allocation[i][r] == 0 for r in range(r_len)):
            finish[i] = True

    step_trace: list[dict[str, Any]] = []
    log.emit(
        "SIMULATION_INITIALIZED",
        f"Deadlock Detection initialized with {p_len} processes. Initial Available: {work}.",
        available=list(work),
    )

    step = 0
    while True:
        found = False
        for i in range(p_len):
            if not finish[i]:
                can_satisfy = all(state.request[i][r] <= work[r] for r in range(r_len))
                if can_satisfy:
                    found = True
                    step += 1
                    pid = pids[i]
                    old_work = list(work)
                    for r in range(r_len):
                        work[r] += state.allocation[i][r]
                    finish[i] = True

                    step_info = {
                        "step": step,
                        "pid": pid,
                        "request": list(state.request[i]),
                        "work_before": old_work,
                        "allocation": list(state.allocation[i]),
                        "work_after": list(work),
                        "finish_status": list(finish),
                    }
                    step_trace.append(step_info)

                    log.emit(
                        "PROCESS_EXECUTED",
                        f"Step {step}: Outstanding request of {pid} ({state.request[i]}) can be satisfied by Work ({old_work}). {pid} releases {state.allocation[i]}. Work becomes {work}.",
                        time=step,
                        entity_id=pid,
                        **step_info,
                    )
                    break

        if not found:
            break

    deadlocked_pids = [pids[i] for i in range(p_len) if not finish[i]]
    is_deadlocked = len(deadlocked_pids) > 0

    if is_deadlocked:
        log.emit(
            "DEADLOCK_DETECTED",
            f"DEADLOCK DETECTED! Processes involved in deadlock: {deadlocked_pids}.",
            deadlocked_processes=deadlocked_pids,
            final_work=work,
        )
    else:
        log.emit(
            "NO_DEADLOCK_DETECTED",
            "No deadlock detected. All processes can complete their requested execution.",
            final_work=work,
        )

    metrics = {
        "is_deadlocked": is_deadlocked,
        "deadlocked_processes": deadlocked_pids,
        "deadlocked_count": len(deadlocked_pids),
        "initial_available": list(state.available),
        "final_work": work,
    }

    return SimulationResult(
        module=MODULE,
        algorithm="deadlock_detection",
        input_summary={
            "process_ids": pids,
            "resource_types": rtypes,
            "available": list(state.available),
            "allocation": [list(row) for row in state.allocation],
            "request": [list(row) for row in state.request],
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={
            "is_deadlocked": is_deadlocked,
            "deadlocked_processes": deadlocked_pids,
            "step_trace": step_trace,
            "final_work": work,
            "finish_vector": finish,
        },
        notes=[
            "Deadlock Detection tests whether outstanding requests can be granted with remaining available resources.",
            "Unlike avoidance (Banker's), detection deals with current actual requests, not theoretical maximum limits.",
            "Any process for which Finish[i] == False at the end of the algorithm is deadlocked.",
        ],
    )
