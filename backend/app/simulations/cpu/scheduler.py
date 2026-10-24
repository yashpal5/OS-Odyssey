"""Single-CPU scheduling simulator (FR-02, Technical Design §7).

Model
-----
* Discrete, integer model time. One CPU. Each process has a single CPU burst.
* Context-switch cost is zero.
* The simulator advances one time unit at a time while the CPU is busy and
  jumps straight to the next arrival while it is idle (emitting ``CPU_IDLE``).

Ordering conventions (documented and tested)
--------------------------------------------
* At any instant, arrivals at time ``t`` are admitted to the ready queue
  *before* any preemption/quantum decision made at ``t``.
* Tie-break for equal candidates: earlier arrival time, then earlier position
  in the input list.
* Round Robin: a process whose quantum expires at ``t`` is re-queued *after*
  processes that arrived at ``t``. If the ready queue is empty on expiry the
  process keeps the CPU with a fresh quantum (``QUANTUM_RENEWED``) and a new
  Gantt segment is started, so no segment ever exceeds the quantum.
* SRTF / preemptive Priority: preemption happens only when a ready process is
  *strictly* better than the running one, avoiding needless switches.
* Priority: ``priority_order='lower_first'`` (default) means a smaller number
  is a higher priority.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal

from ...core.errors import DomainConstraintError, InputLimitExceededError, detail
from ...core.events import EventLog
from ...core.limits import (
    CPU_MAX_ARRIVAL,
    CPU_MAX_BURST,
    CPU_MAX_PRIORITY,
    CPU_MAX_PROCESSES,
    CPU_MAX_QUANTUM,
    MAX_EVENTS,
)
from ...core.metrics import mean, ratio
from ...core.results import SimulationResult

MODULE = "cpu_scheduling"

ALGORITHMS: tuple[str, ...] = (
    "fcfs",
    "sjf",
    "srtf",
    "round_robin",
    "priority",
    "priority_preemptive",
)
ALGORITHM_LABELS = {
    "fcfs": "First-Come, First-Served",
    "sjf": "Shortest Job First (non-preemptive)",
    "srtf": "Shortest Remaining Time First",
    "round_robin": "Round Robin",
    "priority": "Priority (non-preemptive)",
    "priority_preemptive": "Priority (preemptive)",
}
PREEMPTIVE = frozenset({"srtf", "round_robin", "priority_preemptive"})
NEEDS_PRIORITY = frozenset({"priority", "priority_preemptive"})
NEEDS_QUANTUM = frozenset({"round_robin"})

PriorityOrder = Literal["lower_first", "higher_first"]

_COMMON_NOTES = [
    "Arrivals at time t join the ready queue before any scheduling decision at t.",
    "Ties are broken by earlier arrival time, then by position in the input list.",
    "Context-switch overhead is modelled as zero.",
]
_ALGO_NOTES = {
    "fcfs": ["Processes run to completion in arrival order."],
    "sjf": ["The ready process with the smallest burst runs to completion (no preemption)."],
    "srtf": [
        "A running process is preempted only if a ready process has strictly less remaining time.",
    ],
    "round_robin": [
        "A process whose quantum expires is re-queued after processes arriving at the same instant.",
        "If no other process is ready when the quantum expires, the process continues with a new quantum.",
    ],
    "priority": ["The ready process with the best priority runs to completion (no preemption)."],
    "priority_preemptive": [
        "A running process is preempted only if a ready process has strictly better priority.",
    ],
}


@dataclass(frozen=True)
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int | None = None


@dataclass(frozen=True)
class CpuConfig:
    algorithm: str
    quantum: int | None = None
    priority_order: PriorityOrder = "lower_first"


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate(processes: Sequence[Process], config: CpuConfig) -> None:
    """Domain validation. Raises before any simulation work is done."""
    if config.algorithm not in ALGORITHMS:
        raise DomainConstraintError(
            f"Unknown CPU scheduling algorithm '{config.algorithm}'.",
            [detail("algorithm", "unknown_algorithm")],
        )
    if not processes:
        raise DomainConstraintError(
            "At least one process is required.", [detail("processes", "must_not_be_empty")]
        )
    if len(processes) > CPU_MAX_PROCESSES:
        raise InputLimitExceededError(
            f"At most {CPU_MAX_PROCESSES} processes are supported.",
            [detail("processes", "too_many_items")],
        )

    issues: list[dict[str, str]] = []
    seen: set[str] = set()
    for idx, p in enumerate(processes):
        base = f"processes.{idx}"
        if not p.pid:
            issues.append(detail(f"{base}.pid", "must_not_be_empty"))
        elif p.pid in seen:
            issues.append(detail(f"{base}.pid", "duplicate_pid"))
        seen.add(p.pid)
        if not _is_int(p.arrival_time) or not 0 <= p.arrival_time <= CPU_MAX_ARRIVAL:
            issues.append(detail(f"{base}.arrival_time", f"must_be_between_0_and_{CPU_MAX_ARRIVAL}"))
        if not _is_int(p.burst_time) or not 0 < p.burst_time <= CPU_MAX_BURST:
            issues.append(detail(f"{base}.burst_time", f"must_be_between_1_and_{CPU_MAX_BURST}"))
        if config.algorithm in NEEDS_PRIORITY:
            if p.priority is None:
                issues.append(detail(f"{base}.priority", "required_for_priority_scheduling"))
            elif not _is_int(p.priority) or not 0 <= p.priority <= CPU_MAX_PRIORITY:
                issues.append(detail(f"{base}.priority", f"must_be_between_0_and_{CPU_MAX_PRIORITY}"))

    if config.algorithm in NEEDS_QUANTUM:
        q = config.quantum
        if q is None:
            issues.append(detail("quantum", "required_for_round_robin"))
        elif not _is_int(q) or not 0 < q <= CPU_MAX_QUANTUM:
            issues.append(detail("quantum", f"must_be_between_1_and_{CPU_MAX_QUANTUM}"))

    if config.priority_order not in ("lower_first", "higher_first"):
        issues.append(detail("priority_order", "must_be_lower_first_or_higher_first"))

    if issues:
        first = issues[0]
        raise DomainConstraintError(
            f"Invalid CPU workload: {first['field']} {first['issue'].replace('_', ' ')}.", issues
        )


def simulate(
    processes: Sequence[Process], config: CpuConfig, *, max_events: int = MAX_EVENTS
) -> SimulationResult:
    validate(processes, config)

    algo = config.algorithm
    procs = list(processes)
    n = len(procs)
    pid = [p.pid for p in procs]
    arrival_order = sorted(range(n), key=lambda i: (procs[i].arrival_time, i))

    remaining = [p.burst_time for p in procs]
    first_start: list[int | None] = [None] * n
    completion: list[int | None] = [None] * n
    completion_order: list[str] = []
    segments: list[dict[str, Any]] = []
    log = EventLog(max_events)

    ready: list[int] = []
    next_arrival = 0
    t = 0
    current: int | None = None
    slice_used = 0
    completed = 0
    last_run: int | None = None
    context_switches = 0
    preemptions = 0

    def prio_value(i: int) -> int:
        value = procs[i].priority or 0
        return value if config.priority_order == "lower_first" else -value

    def select_key(i: int) -> tuple:
        if algo == "fcfs":
            return (procs[i].arrival_time, i)
        if algo == "sjf":
            return (procs[i].burst_time, procs[i].arrival_time, i)
        if algo == "srtf":
            return (remaining[i], procs[i].arrival_time, i)
        # priority / priority_preemptive
        return (prio_value(i), procs[i].arrival_time, i)

    def queue_pids() -> list[str]:
        return [pid[i] for i in ready]

    def preempt(i: int, reason: str, message: str) -> None:
        nonlocal current, preemptions
        ready.append(i)
        preemptions += 1
        log.emit(
            "PROCESS_PREEMPTED",
            message,
            time=t,
            entity_id=pid[i],
            reason=reason,
            remaining=remaining[i],
            transition={"from": "RUNNING", "to": "READY"},
            ready_queue=queue_pids(),
        )
        current = None

    while completed < n:
        # 1. Admit every arrival at (or before) the current instant.
        while next_arrival < n and procs[arrival_order[next_arrival]].arrival_time <= t:
            i = arrival_order[next_arrival]
            next_arrival += 1
            ready.append(i)
            log.emit(
                "PROCESS_ARRIVED",
                f"{pid[i]} arrives (burst {procs[i].burst_time}) and joins the ready queue.",
                time=t,
                entity_id=pid[i],
                burst_time=procs[i].burst_time,
                priority=procs[i].priority,
                transition={"from": "NEW", "to": "READY"},
                ready_queue=queue_pids(),
            )

        # 2. Preemption / quantum decisions for the running process.
        if current is not None:
            if algo == "round_robin" and slice_used >= (config.quantum or 0):
                if ready:
                    preempt(
                        current,
                        "quantum_expired",
                        f"Time quantum expired; {pid[current]} returns to READY "
                        f"with {remaining[current]} unit(s) remaining.",
                    )
                else:
                    slice_used = 0
                    segments.append({"pid": pid[current], "start": t, "end": t, "idle": False})
                    log.emit(
                        "QUANTUM_RENEWED",
                        f"Time quantum expired but no other process is ready; "
                        f"{pid[current]} continues with a new quantum.",
                        time=t,
                        entity_id=pid[current],
                        remaining=remaining[current],
                    )
            elif algo == "srtf" and ready:
                best = min(ready, key=select_key)
                if remaining[best] < remaining[current]:
                    preempt(
                        current,
                        "shorter_remaining_time",
                        f"{pid[best]} (remaining {remaining[best]}) is shorter than running "
                        f"{pid[current]} (remaining {remaining[current]}); {pid[current]} is preempted.",
                    )
            elif algo == "priority_preemptive" and ready:
                best = min(ready, key=select_key)
                if prio_value(best) < prio_value(current):
                    preempt(
                        current,
                        "higher_priority_ready",
                        f"{pid[best]} (priority {procs[best].priority}) outranks running "
                        f"{pid[current]} (priority {procs[current].priority}); {pid[current]} is preempted.",
                    )

        # 3. Dispatch if the CPU is free.
        if current is None:
            if not ready:
                # Nothing ready: CPU idles until the next arrival.
                next_t = procs[arrival_order[next_arrival]].arrival_time
                segments.append({"pid": None, "start": t, "end": next_t, "idle": True})
                log.emit(
                    "CPU_IDLE",
                    f"No process is ready; the CPU is idle until t={next_t}.",
                    time=t,
                    until=next_t,
                )
                t = next_t
                continue

            if algo == "round_robin":
                current = ready.pop(0)
            else:
                current = min(ready, key=select_key)
                ready.remove(current)
            slice_used = 0
            if first_start[current] is None:
                first_start[current] = t
            if last_run is not None and last_run != current:
                context_switches += 1
            segments.append({"pid": pid[current], "start": t, "end": t, "idle": False})
            log.emit(
                "PROCESS_DISPATCHED",
                f"{pid[current]} is dispatched to the CPU (remaining {remaining[current]}).",
                time=t,
                entity_id=pid[current],
                remaining=remaining[current],
                first_dispatch=first_start[current] == t,
                transition={"from": "READY", "to": "RUNNING"},
                ready_queue=queue_pids(),
            )

        # 4. Execute one unit of model time.
        remaining[current] -= 1
        slice_used += 1
        t += 1
        segments[-1]["end"] = t
        last_run = current

        if remaining[current] == 0:
            completion[current] = t
            completion_order.append(pid[current])
            completed += 1
            log.emit(
                "PROCESS_COMPLETED",
                f"{pid[current]} completes at t={t}.",
                time=t,
                entity_id=pid[current],
                transition={"from": "RUNNING", "to": "TERMINATED"},
                ready_queue=queue_pids(),
            )
            current = None

    # ---- Metrics derived from the execution above ----
    per_process = []
    for i, p in enumerate(procs):
        ct = completion[i]
        start = first_start[i]
        assert ct is not None and start is not None
        tat = ct - p.arrival_time
        per_process.append(
            {
                "pid": p.pid,
                "arrival_time": p.arrival_time,
                "burst_time": p.burst_time,
                "priority": p.priority,
                "first_start": start,
                "completion_time": ct,
                "turnaround_time": tat,
                "waiting_time": tat - p.burst_time,
                "response_time": start - p.arrival_time,
            }
        )

    start_time = min(p.arrival_time for p in procs)
    end_time = t
    span = end_time - start_time
    busy = sum(p.burst_time for p in procs)
    idle_total = sum(s["end"] - s["start"] for s in segments if s["idle"])

    metrics = {
        "averages": {
            "turnaround_time": mean(r["turnaround_time"] for r in per_process),
            "waiting_time": mean(r["waiting_time"] for r in per_process),
            "response_time": mean(r["response_time"] for r in per_process),
        },
        "per_process": per_process,
        "start_time": start_time,
        "end_time": end_time,
        "makespan": span,
        "busy_time": busy,
        "idle_time": idle_total,
        "cpu_utilization": ratio(busy, span),
        "throughput": ratio(n, span),
        "context_switches": context_switches,
        "preemptions": preemptions,
    }

    log.emit(
        "SIMULATION_COMPLETED",
        f"All {n} processes finished at t={end_time}. Average waiting time "
        f"{metrics['averages']['waiting_time']}, average turnaround "
        f"{metrics['averages']['turnaround_time']}.",
        time=end_time,
        averages=metrics["averages"],
    )

    return SimulationResult(
        module=MODULE,
        algorithm=algo,
        input_summary={
            "process_count": n,
            "quantum": config.quantum if algo in NEEDS_QUANTUM else None,
            "priority_order": config.priority_order if algo in NEEDS_PRIORITY else None,
            "processes": [
                {
                    "pid": p.pid,
                    "arrival_time": p.arrival_time,
                    "burst_time": p.burst_time,
                    **({"priority": p.priority} if p.priority is not None else {}),
                }
                for p in procs
            ],
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={
            "gantt": segments,
            "completion_order": completion_order,
            "end_time": end_time,
        },
        notes=_COMMON_NOTES + _ALGO_NOTES[algo],
    )
