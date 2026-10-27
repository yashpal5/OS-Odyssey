"""Orchestration layer: validate -> run core engine -> record activity.

Both the FastAPI routes and the Bash CLI call these functions, which
guarantees identical results across interfaces (Technical Design §1).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from pydantic import ValidationError

from ..core.errors import DomainConstraintError, InputLimitExceededError, InvalidInputError, OdysseyError, detail
from ..core.limits import MAX_COMPARE_ALGORITHMS, SCHEMA_VERSION
from ..core.results import new_run_id
from ..schemas.compare import CompareRequest
from ..schemas.cpu import CpuScheduleRequest, CpuWorkload
from ..schemas.deadlock import DeadlockDetectionRequest, DeadlockSafetyRequest
from ..schemas.disk import DiskScheduleRequest
from ..schemas.memory import MemoryAllocationRequest, PageReplacementRequest
from ..schemas.synchronization import SynchronizationRequest
from ..simulations import cpu, deadlock, disk, memory, synchronization
from .history import store

# Metrics meaningful for comparison, per module: (key path, label, lower_is_better)
COMPARE_METRICS: dict[str, list[tuple[str, str, bool]]] = {
    "cpu_scheduling": [
        ("averages.waiting_time", "Avg waiting time", True),
        ("averages.turnaround_time", "Avg turnaround time", True),
        ("averages.response_time", "Avg response time", True),
        ("context_switches", "Context switches", True),
        ("cpu_utilization", "CPU utilization", False),
        ("throughput", "Throughput", False),
        ("makespan", "Makespan", True),
    ],
    "memory_allocation": [
        ("processes_allocated", "Processes allocated", False),
        ("processes_failed", "Processes failed", True),
        ("allocation_success_rate", "Success rate", False),
        ("memory_utilization", "Memory utilization", False),
        ("total_free", "Total free remaining", True),
        ("external_fragmentation", "External fragmentation", True),
    ],
    "page_replacement": [
        ("page_faults", "Page faults", True),
        ("page_hits", "Page hits", False),
        ("fault_rate", "Fault rate", True),
        ("hit_rate", "Hit rate", False),
    ],
    "disk_scheduling": [
        ("total_head_movement", "Total head movement", True),
        ("average_seek_distance", "Avg seek distance", True),
        ("direction_changes", "Direction changes", True),
        ("wraparounds", "Wraparounds", True),
    ],
}


def validation_error_from_pydantic(exc: ValidationError, prefix: tuple = ()) -> InvalidInputError:
    details = []
    for err in exc.errors():
        loc = [str(p) for p in (*prefix, *err.get("loc", ()))]
        details.append(detail(".".join(loc) or "body", err.get("type", "invalid")))
    first = exc.errors()[0] if exc.errors() else {}
    field = details[0]["field"] if details else "body"
    message = f"{field}: {first.get('msg', 'invalid value')}"
    return InvalidInputError(message, details)


def _timed(module: str, algorithm: str | None, source: str, fn: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        result = fn()
    except OdysseyError as exc:
        store.record_failure(module, algorithm, exc.code, (time.perf_counter() - started) * 1000, source)
        raise
    except Exception:
        store.record_failure(module, algorithm, "INTERNAL_ERROR", (time.perf_counter() - started) * 1000, source)
        raise
    store.save(result, (time.perf_counter() - started) * 1000, source)
    return result


# ---------------------------------------------------------------- CPU

def _cpu_core(workload: CpuWorkload, algorithm: str) -> dict[str, Any]:
    processes = [cpu.Process(**p.model_dump()) for p in workload.processes]
    config = cpu.CpuConfig(
        algorithm=algorithm, quantum=workload.quantum, priority_order=workload.priority_order
    )
    return cpu.simulate(processes, config).to_dict()


def run_cpu(request: CpuScheduleRequest | dict[str, Any], source: str = "api") -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = CpuScheduleRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(cpu.scheduler.MODULE, req.algorithm, source, lambda: _cpu_core(req, req.algorithm))


# ---------------------------------------------------------------- Memory Allocation

def _mem_alloc_core(request: MemoryAllocationRequest) -> dict[str, Any]:
    blocks = [memory.Block(block_id=b.block_id, size=b.size) for b in request.blocks]
    processes = [memory.MemoryProcess(pid=p.pid, size=p.size) for p in request.processes]
    config = memory.MemoryAllocationConfig(algorithm=request.algorithm)
    return memory.simulate_allocation(blocks, processes, config).to_dict()


def run_memory_allocation(
    request: MemoryAllocationRequest | dict[str, Any], source: str = "api"
) -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = MemoryAllocationRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(memory.contiguous.MODULE, req.algorithm, source, lambda: _mem_alloc_core(req))


# ---------------------------------------------------------------- Page Replacement

def _page_rep_core(request: PageReplacementRequest) -> dict[str, Any]:
    config = memory.PageReplacementConfig(algorithm=request.algorithm, frame_count=request.frame_count)
    return memory.simulate_page_replacement(request.reference_string, config).to_dict()


def run_page_replacement(
    request: PageReplacementRequest | dict[str, Any], source: str = "api"
) -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = PageReplacementRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(memory.paging.MODULE, req.algorithm, source, lambda: _page_rep_core(req))


# ---------------------------------------------------------------- Deadlock (Banker's & Detection)

def _deadlock_safety_core(request: DeadlockSafetyRequest) -> dict[str, Any]:
    state = deadlock.DeadlockState(
        process_ids=request.process_ids,
        resource_types=request.resource_types,
        available=request.available,
        allocation=request.allocation,
        maximum=request.maximum,
    )
    return deadlock.simulate_bankers_safety(state).to_dict()


def run_deadlock_safety(
    request: DeadlockSafetyRequest | dict[str, Any], source: str = "api"
) -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = DeadlockSafetyRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(deadlock.banker.MODULE, "bankers_safety", source, lambda: _deadlock_safety_core(req))


def _deadlock_detect_core(request: DeadlockDetectionRequest) -> dict[str, Any]:
    state = deadlock.DeadlockState(
        process_ids=request.process_ids,
        resource_types=request.resource_types,
        available=request.available,
        allocation=request.allocation,
        request=request.request,
    )
    return deadlock.simulate_deadlock_detection(state).to_dict()


def run_deadlock_detection(
    request: DeadlockDetectionRequest | dict[str, Any], source: str = "api"
) -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = DeadlockDetectionRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(deadlock.banker.MODULE, "deadlock_detection", source, lambda: _deadlock_detect_core(req))


# ---------------------------------------------------------------- Disk Scheduling

def _disk_core(request: DiskScheduleRequest) -> dict[str, Any]:
    config = disk.scheduler.DiskConfig(
        algorithm=request.algorithm,
        head=request.head,
        disk_min=request.disk_min,
        disk_max=request.disk_max,
        direction=request.direction,
        count_wraparound=request.count_wraparound,
    )
    return disk.scheduler.simulate(request.requests, config).to_dict()


def run_disk(request: DiskScheduleRequest | dict[str, Any], source: str = "api") -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = DiskScheduleRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(disk.scheduler.MODULE, req.algorithm, source, lambda: _disk_core(req))


# ---------------------------------------------------------------- Synchronization

def _sync_core(request: SynchronizationRequest) -> dict[str, Any]:
    config = synchronization.SyncConfig(
        scenario=request.scenario,
        threads=request.threads,
        iterations=request.iterations,
        schedule_mode=request.schedule_mode,
        custom_schedule=request.custom_schedule,
        buffer_size=request.buffer_size,
        invert_buffer_locks=request.invert_buffer_locks,
    )
    return synchronization.simulate_synchronization(config).to_dict()


def run_synchronization(
    request: SynchronizationRequest | dict[str, Any], source: str = "api"
) -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = SynchronizationRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None
    req = request
    return _timed(synchronization.interleaving.MODULE, req.scenario, source, lambda: _sync_core(req))


# ---------------------------------------------------------------- Compare

def _get_path(data: dict[str, Any], path: str) -> Any:
    for part in path.split("."):
        data = data[part]
    return data


def compare(request: CompareRequest | dict[str, Any], source: str = "api") -> dict[str, Any]:
    if isinstance(request, dict):
        try:
            request = CompareRequest.model_validate(request)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc) from None

    algorithms = list(dict.fromkeys(request.algorithms))  # de-duplicate, keep order
    if len(algorithms) > MAX_COMPARE_ALGORITHMS:
        raise InputLimitExceededError(
            f"At most {MAX_COMPARE_ALGORITHMS} algorithms can be compared at once.",
            [detail("algorithms", "too_many_items")],
        )

    if request.module == "cpu_scheduling":
        unknown = [a for a in algorithms if a not in cpu.ALGORITHMS]
        if unknown:
            raise DomainConstraintError(
                f"Unknown CPU algorithm(s): {', '.join(unknown)}.",
                [detail("algorithms", "unknown_algorithm")],
            )
        try:
            workload = CpuWorkload.model_validate(request.workload)
        except ValidationError as exc:
            raise validation_error_from_pydantic(exc, prefix=("workload",)) from None
        results = [run_cpu(CpuScheduleRequest(algorithm=a, **workload.model_dump()), source) for a in algorithms]
        labels = cpu.ALGORITHM_LABELS
        workload_out = workload.model_dump(exclude_none=True)

    elif request.module == "memory_allocation":
        unknown = [a for a in algorithms if a not in memory.ALLOCATION_ALGORITHMS]
        if unknown:
            raise DomainConstraintError(
                f"Unknown allocation algorithm(s): {', '.join(unknown)}.",
                [detail("algorithms", "unknown_algorithm")],
            )
        try:
            w_blocks = [memory.contiguous.Block(**b) for b in request.workload.get("blocks", [])]
            w_procs = [memory.contiguous.MemoryProcess(**p) for p in request.workload.get("processes", [])]
        except Exception as exc:
            raise InvalidInputError(f"Invalid allocation workload: {exc}") from None

        results = [
            run_memory_allocation(
                MemoryAllocationRequest(
                    algorithm=a,
                    blocks=[{"block_id": b.block_id, "size": b.size} for b in w_blocks],
                    processes=[{"pid": p.pid, "size": p.size} for p in w_procs],
                ),
                source,
            )
            for a in algorithms
        ]
        labels = memory.contiguous.ALLOCATION_LABELS
        workload_out = request.workload

    elif request.module == "page_replacement":
        unknown = [a for a in algorithms if a not in memory.PAGE_ALGORITHMS]
        if unknown:
            raise DomainConstraintError(
                f"Unknown page replacement algorithm(s): {', '.join(unknown)}.",
                [detail("algorithms", "unknown_algorithm")],
            )
        try:
            frame_count = int(request.workload.get("frame_count", 3))
            ref_str = request.workload.get("reference_string", [])
        except Exception as exc:
            raise InvalidInputError(f"Invalid paging workload: {exc}") from None

        results = [
            run_page_replacement(
                PageReplacementRequest(algorithm=a, frame_count=frame_count, reference_string=ref_str),
                source,
            )
            for a in algorithms
        ]
        labels = memory.paging.PAGE_ALGORITHM_LABELS
        workload_out = request.workload

    elif request.module == "disk_scheduling":
        unknown = [a for a in algorithms if a not in disk.scheduler.DISK_ALGORITHMS]
        if unknown:
            raise DomainConstraintError(
                f"Unknown disk scheduling algorithm(s): {', '.join(unknown)}.",
                [detail("algorithms", "unknown_algorithm")],
            )
        try:
            head = int(request.workload.get("head", 53))
            requests = [int(r) for r in request.workload.get("requests", [])]
            disk_min = int(request.workload.get("disk_min", 0))
            disk_max = int(request.workload.get("disk_max", 199))
            direction = request.workload.get("direction", "up")
            count_wraparound = bool(request.workload.get("count_wraparound", True))
        except Exception as exc:
            raise InvalidInputError(f"Invalid disk workload: {exc}") from None

        results = [
            run_disk(
                DiskScheduleRequest(
                    algorithm=a,
                    head=head,
                    requests=requests,
                    disk_min=disk_min,
                    disk_max=disk_max,
                    direction=direction,
                    count_wraparound=count_wraparound,
                ),
                source,
            )
            for a in algorithms
        ]
        labels = disk.scheduler.DISK_ALGORITHM_LABELS
        workload_out = request.workload

    else:
        raise DomainConstraintError(f"Module '{request.module}' does not support comparison.")

    metric_defs = COMPARE_METRICS[request.module]
    table = []
    for res in results:
        row = {
            "algorithm": res["algorithm"],
            "label": labels.get(res["algorithm"], res["algorithm"]),
            "run_id": res["run_id"],
        }
        for key, _, _ in metric_defs:
            row[key] = _get_path(res["metrics"], key)
        table.append(row)

    return {
        "schema_version": SCHEMA_VERSION,
        "comparison_id": new_run_id().replace("run_", "cmp_"),
        "module": request.module,
        "algorithms": algorithms,
        "workload": workload_out,
        "metrics": [{"key": k, "label": label, "lower_is_better": lib} for k, label, lib in metric_defs],
        "table": table,
        "observations": _observations(table, metric_defs),
        "results": results,
    }


def _observations(table: list[dict[str, Any]], metric_defs: list[tuple[str, str, bool]]) -> list[str]:
    """Plain-language observations computed from the comparison table."""
    if len(table) < 2:
        return ["Add at least two algorithms to see comparative observations."]
    notes = []
    for key, label, lower_is_better in metric_defs[:4]:
        values = [row[key] for row in table]
        best_val = min(values) if lower_is_better else max(values)
        worst_val = max(values) if lower_is_better else min(values)
        best = [row["label"] for row in table if row[key] == best_val]
        if best_val == worst_val:
            notes.append(f"All algorithms tie on {label.lower()} ({best_val}) for this workload.")
        else:
            worst = [row["label"] for row in table if row[key] == worst_val]
            notes.append(
                f"{' and '.join(best)} {'gives' if len(best) == 1 else 'give'} the "
                f"{'lowest' if lower_is_better else 'highest'} {label.lower()} ({best_val}); "
                f"{' and '.join(worst)} {'is' if len(worst) == 1 else 'are'} weakest ({worst_val})."
            )
    notes.append("Results apply to this workload only; a different workload can change the ranking.")
    return notes
