"""Synchronization simulation engine with discrete controlled interleavings.

Scenarios:
1. race_condition (Lost Update):
   Micro-steps: READ -> COMPUTE -> WRITE without lock. Demonstrates lost updates.
2. mutex_counter:
   Micro-steps: LOCK -> READ -> COMPUTE -> WRITE -> UNLOCK. Enforces mutual exclusion.
3. bounded_buffer:
   Producer/Consumer with semaphores (empty, full, mutex). Demonstrates synchronization,
   blocking on empty/full, and optional inverted-lock deadlock.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from ...core.errors import DomainConstraintError, InputLimitExceededError, detail
from ...core.events import EventLog
from ...core.limits import (
    MAX_EVENTS,
    SYNC_MAX_BUFFER_SIZE,
    SYNC_MAX_ITERATIONS,
    SYNC_MAX_STEPS,
    SYNC_MAX_THREADS,
)
from ...core.results import SimulationResult

MODULE = "synchronization"

SYNC_SCENARIOS = ("race_condition", "mutex_counter", "bounded_buffer")


@dataclass(frozen=True)
class SyncConfig:
    scenario: Literal["race_condition", "mutex_counter", "bounded_buffer"]
    threads: int = 2
    iterations: int = 2
    schedule_mode: Literal["preemptive", "cooperative", "custom"] = "preemptive"
    custom_schedule: list[str] | None = None
    buffer_size: int = 3
    invert_buffer_locks: bool = False  # If True, wait(mutex) before wait(empty/full) to trigger deadlock


def validate_sync_config(config: SyncConfig) -> None:
    if config.scenario not in SYNC_SCENARIOS:
        raise DomainConstraintError(
            f"Unknown synchronization scenario '{config.scenario}'.",
            [detail("scenario", "unknown_scenario")],
        )
    if not (2 <= config.threads <= SYNC_MAX_THREADS):
        raise DomainConstraintError(
            f"Thread count must be between 2 and {SYNC_MAX_THREADS}.",
            [detail("threads", f"must_be_between_2_and_{SYNC_MAX_THREADS}")],
        )
    if not (1 <= config.iterations <= SYNC_MAX_ITERATIONS):
        raise DomainConstraintError(
            f"Iterations per thread must be between 1 and {SYNC_MAX_ITERATIONS}.",
            [detail("iterations", f"must_be_between_1_and_{SYNC_MAX_ITERATIONS}")],
        )
    if config.scenario == "bounded_buffer":
        if not (1 <= config.buffer_size <= SYNC_MAX_BUFFER_SIZE):
            raise DomainConstraintError(
                f"Buffer size must be between 1 and {SYNC_MAX_BUFFER_SIZE}.",
                [detail("buffer_size", f"must_be_between_1_and_{SYNC_MAX_BUFFER_SIZE}")],
            )
    if config.schedule_mode == "custom":
        if not config.custom_schedule:
            raise DomainConstraintError(
                "custom_schedule list is required when schedule_mode is 'custom'.",
                [detail("custom_schedule", "must_not_be_empty")],
            )
        if len(config.custom_schedule) > SYNC_MAX_STEPS:
            raise InputLimitExceededError(
                f"custom_schedule cannot exceed {SYNC_MAX_STEPS} steps.",
                [detail("custom_schedule", "too_many_steps")],
            )


@dataclass
class ThreadState:
    tid: str
    role: str  # "worker", "producer", "consumer"
    program_counter: int = 0
    instructions: list[dict[str, Any]] = field(default_factory=list)
    local_reg: int = 0
    state: str = "READY"  # "READY", "RUNNING", "BLOCKED", "TERMINATED"
    blocked_on: str | None = None
    completed_iterations: int = 0


def _build_instructions_counter(with_mutex: bool, iterations: int) -> list[dict[str, Any]]:
    instrs: list[dict[str, Any]] = []
    for it in range(iterations):
        if with_mutex:
            instrs.append({"op": "LOCK", "target": "mutex", "iter": it})
        instrs.append({"op": "READ", "target": "counter", "iter": it})
        instrs.append({"op": "COMPUTE", "target": "local_reg", "iter": it})
        instrs.append({"op": "WRITE", "target": "counter", "iter": it})
        if with_mutex:
            instrs.append({"op": "UNLOCK", "target": "mutex", "iter": it})
    return instrs


def _build_instructions_bounded(role: str, iterations: int, invert: bool) -> list[dict[str, Any]]:
    instrs: list[dict[str, Any]] = []
    for it in range(iterations):
        if role == "producer":
            if invert:
                instrs.append({"op": "WAIT_MUTEX", "target": "mutex", "iter": it})
                instrs.append({"op": "WAIT_EMPTY", "target": "empty", "iter": it})
            else:
                instrs.append({"op": "WAIT_EMPTY", "target": "empty", "iter": it})
                instrs.append({"op": "WAIT_MUTEX", "target": "mutex", "iter": it})
            instrs.append({"op": "PRODUCE", "target": "buffer", "iter": it})
            instrs.append({"op": "SIGNAL_MUTEX", "target": "mutex", "iter": it})
            instrs.append({"op": "SIGNAL_FULL", "target": "full", "iter": it})
        else:  # consumer
            if invert:
                instrs.append({"op": "WAIT_MUTEX", "target": "mutex", "iter": it})
                instrs.append({"op": "WAIT_FULL", "target": "full", "iter": it})
            else:
                instrs.append({"op": "WAIT_FULL", "target": "full", "iter": it})
                instrs.append({"op": "WAIT_MUTEX", "target": "mutex", "iter": it})
            instrs.append({"op": "CONSUME", "target": "buffer", "iter": it})
            instrs.append({"op": "SIGNAL_MUTEX", "target": "mutex", "iter": it})
            instrs.append({"op": "SIGNAL_EMPTY", "target": "empty", "iter": it})
    return instrs


def simulate_synchronization(config: SyncConfig, *, max_events: int = MAX_EVENTS) -> SimulationResult:
    validate_sync_config(config)
    log = EventLog(max_events)
    threads: dict[str, ThreadState] = {}

    # Initialize threads
    if config.scenario in ("race_condition", "mutex_counter"):
        with_mutex = (config.scenario == "mutex_counter")
        for i in range(1, config.threads + 1):
            tid = f"T{i}"
            threads[tid] = ThreadState(
                tid=tid,
                role="worker",
                instructions=_build_instructions_counter(with_mutex, config.iterations),
            )
    else:  # bounded_buffer
        prod_count = max(1, config.threads // 2)
        cons_count = config.threads - prod_count
        p_idx = 1
        for _ in range(prod_count):
            tid = f"P{p_idx}"
            threads[tid] = ThreadState(
                tid=tid,
                role="producer",
                instructions=_build_instructions_bounded("producer", config.iterations, config.invert_buffer_locks),
            )
            p_idx += 1
        c_idx = 1
        for _ in range(cons_count):
            tid = f"C{c_idx}"
            threads[tid] = ThreadState(
                tid=tid,
                role="consumer",
                instructions=_build_instructions_bounded("consumer", config.iterations, config.invert_buffer_locks),
            )
            c_idx += 1

    # Shared State
    counter = 0
    mutex_holder: str | None = None
    mutex_waiters: list[str] = []
    empty_sem = config.buffer_size
    empty_waiters: list[str] = []
    full_sem = 0
    full_waiters: list[str] = []
    buffer: list[int] = []
    item_seq = 1

    step_records: list[dict[str, Any]] = []
    time_tick = 0
    lost_updates = 0
    context_switches = 0
    last_tid: str | None = None
    deadlock_detected = False

    log.emit(
        "SIMULATION_INITIALIZED",
        f"Initialized {config.scenario} with {len(threads)} threads.",
        time=0,
        threads=list(threads.keys()),
        scenario=config.scenario,
    )

    # Determine execution steps
    thread_order = list(threads.keys())

    def get_next_tid() -> str | None:
        if config.schedule_mode == "custom" and config.custom_schedule:
            if time_tick < len(config.custom_schedule):
                return config.custom_schedule[time_tick]
            return None

        if config.schedule_mode == "cooperative":
            for t in thread_order:
                if threads[t].state != "TERMINATED":
                    return t
            return None

        # preemptive race schedule
        # Alternate turns between ready threads to maximize race condition window
        ready_candidates = [t for t in thread_order if threads[t].state == "READY"]
        if not ready_candidates:
            return None

        if config.scenario == "race_condition" and len(ready_candidates) >= 2:
            # Specially crafted race interleaving if 2 threads:
            # T1 READ, T2 READ, T1 COMPUTE, T1 WRITE, T2 COMPUTE, T2 WRITE ...
            t1, t2 = ready_candidates[0], ready_candidates[1]
            pc1 = threads[t1].program_counter
            pc2 = threads[t2].program_counter
            # Look at current instruction op of T1 and T2
            op1 = threads[t1].instructions[pc1]["op"]
            op2 = threads[t2].instructions[pc2]["op"]

            if op1 == "READ" and op2 == "READ":
                return t1 if last_tid != t1 else t2
            if op1 in ("COMPUTE", "WRITE") and op2 == "READ":
                return t2  # force T2 to read stale value before T1 writes!
            if op1 == "WRITE":
                return t1
            return ready_candidates[0]

        # Round-robin for others
        next_idx = 0
        if last_tid and last_tid in ready_candidates:
            next_idx = (ready_candidates.index(last_tid) + 1) % len(ready_candidates)
        return ready_candidates[next_idx]

    while time_tick < SYNC_MAX_STEPS:
        # Check if all terminated
        if all(th.state == "TERMINATED" for th in threads.values()):
            break

        # Check for deadlock (threads not terminated, but none are READY)
        runnable = [th for th in threads.values() if th.state == "READY"]
        if not runnable and any(th.state == "BLOCKED" for th in threads.values()):
            deadlock_detected = True
            log.emit(
                "DEADLOCK_DETECTED",
                "Deadlock occurred! All non-terminated threads are blocked waiting for semaphores/locks.",
                time=time_tick,
                blocked_threads={t: th.blocked_on for t, th in threads.items() if th.state == "BLOCKED"},
            )
            break

        current_tid = get_next_tid()
        if not current_tid or current_tid not in threads:
            break

        th = threads[current_tid]
        if th.state == "TERMINATED":
            time_tick += 1
            continue

        if th.state == "BLOCKED":
            # Thread is blocked; cannot step
            time_tick += 1
            continue

        if last_tid != current_tid:
            context_switches += 1
            last_tid = current_tid

        time_tick += 1
        instr = th.instructions[th.program_counter]
        op = instr["op"]
        th.program_counter += 1

        step_info: dict[str, Any] = {
            "time": time_tick,
            "tid": current_tid,
            "op": op,
            "target": instr["target"],
            "program_counter": th.program_counter,
        }

        # Execute instruction
        if op == "READ":
            th.local_reg = counter
            step_info["local_reg"] = th.local_reg
            log.emit("INSTRUCTION_READ", f"{current_tid} reads counter ({counter}) into register R.",
                     time=time_tick, tid=current_tid, value=counter)

        elif op == "COMPUTE":
            th.local_reg += 1
            step_info["local_reg"] = th.local_reg
            log.emit("INSTRUCTION_COMPUTE", f"{current_tid} computes R = R + 1 ({th.local_reg}).",
                     time=time_tick, tid=current_tid, value=th.local_reg)

        elif op == "WRITE":
            prev_counter = counter
            counter = th.local_reg
            step_info["counter"] = counter
            th.completed_iterations += 1
            # Check if this write lost an update
            # An update is lost if another thread has already read the old value or if
            # counter didn't advance beyond prev_counter
            if config.scenario == "race_condition" and counter <= prev_counter:
                lost_updates += 1
                log.emit(
                    "LOST_UPDATE_OCCURRED",
                    f"{current_tid} wrote {counter} to counter, overwriting concurrent update (previous counter was {prev_counter})!",
                    time=time_tick,
                    tid=current_tid,
                    written_value=counter,
                    overwritten_value=prev_counter,
                )
            else:
                log.emit("INSTRUCTION_WRITE", f"{current_tid} writes {counter} to counter.",
                         time=time_tick, tid=current_tid, value=counter)

        elif op == "LOCK":
            if mutex_holder is None:
                mutex_holder = current_tid
                log.emit("LOCK_ACQUIRED", f"{current_tid} acquired lock on mutex.",
                         time=time_tick, tid=current_tid)
            else:
                th.state = "BLOCKED"
                th.blocked_on = "mutex"
                mutex_waiters.append(current_tid)
                log.emit("LOCK_BLOCKED", f"{current_tid} blocked waiting for mutex held by {mutex_holder}.",
                         time=time_tick, tid=current_tid, holder=mutex_holder)

        elif op == "UNLOCK":
            if mutex_holder == current_tid:
                if mutex_waiters:
                    next_holder = mutex_waiters.pop(0)
                    mutex_holder = next_holder
                    threads[next_holder].state = "READY"
                    threads[next_holder].blocked_on = None
                    log.emit("LOCK_TRANSFERRED", f"{current_tid} released mutex; handed to {next_holder}.",
                             time=time_tick, tid=current_tid, next_holder=next_holder)
                else:
                    mutex_holder = None
                    log.emit("LOCK_RELEASED", f"{current_tid} released mutex.",
                             time=time_tick, tid=current_tid)

        elif op == "WAIT_EMPTY":
            if empty_sem > 0:
                empty_sem -= 1
                log.emit("SEMAPHORE_DECREMENT", f"{current_tid} decremented empty semaphore to {empty_sem}.",
                         time=time_tick, sem="empty", value=empty_sem)
            else:
                th.state = "BLOCKED"
                th.blocked_on = "empty"
                empty_waiters.append(current_tid)
                log.emit("SEMAPHORE_BLOCKED", f"{current_tid} blocked on empty semaphore (buffer full).",
                         time=time_tick, tid=current_tid, sem="empty")

        elif op == "WAIT_FULL":
            if full_sem > 0:
                full_sem -= 1
                log.emit("SEMAPHORE_DECREMENT", f"{current_tid} decremented full semaphore to {full_sem}.",
                         time=time_tick, sem="full", value=full_sem)
            else:
                th.state = "BLOCKED"
                th.blocked_on = "full"
                full_waiters.append(current_tid)
                log.emit("SEMAPHORE_BLOCKED", f"{current_tid} blocked on full semaphore (buffer empty).",
                         time=time_tick, tid=current_tid, sem="full")

        elif op == "WAIT_MUTEX":
            if mutex_holder is None:
                mutex_holder = current_tid
                log.emit("LOCK_ACQUIRED", f"{current_tid} acquired buffer mutex.",
                         time=time_tick, tid=current_tid)
            else:
                th.state = "BLOCKED"
                th.blocked_on = "mutex"
                mutex_waiters.append(current_tid)
                log.emit("LOCK_BLOCKED", f"{current_tid} blocked on buffer mutex held by {mutex_holder}.",
                         time=time_tick, tid=current_tid)

        elif op == "SIGNAL_MUTEX":
            if mutex_holder == current_tid:
                if mutex_waiters:
                    w = mutex_waiters.pop(0)
                    mutex_holder = w
                    threads[w].state = "READY"
                    threads[w].blocked_on = None
                    log.emit("LOCK_TRANSFERRED", f"{current_tid} passed buffer mutex to {w}.",
                             time=time_tick, tid=current_tid, next_holder=w)
                else:
                    mutex_holder = None
                    log.emit("LOCK_RELEASED", f"{current_tid} released buffer mutex.",
                             time=time_tick, tid=current_tid)

        elif op == "SIGNAL_FULL":
            if full_waiters:
                w = full_waiters.pop(0)
                threads[w].state = "READY"
                threads[w].blocked_on = None
                log.emit("SEMAPHORE_UNBLOCKED", f"{current_tid} signalled full; unblocked {w}.",
                         time=time_tick, tid=current_tid, unblocked=w)
            else:
                full_sem += 1
                log.emit("SEMAPHORE_INCREMENT", f"{current_tid} incremented full semaphore to {full_sem}.",
                         time=time_tick, sem="full", value=full_sem)

        elif op == "SIGNAL_EMPTY":
            if empty_waiters:
                w = empty_waiters.pop(0)
                threads[w].state = "READY"
                threads[w].blocked_on = None
                log.emit("SEMAPHORE_UNBLOCKED", f"{current_tid} signalled empty; unblocked {w}.",
                         time=time_tick, tid=current_tid, unblocked=w)
            else:
                empty_sem += 1
                log.emit("SEMAPHORE_INCREMENT", f"{current_tid} incremented empty semaphore to {empty_sem}.",
                         time=time_tick, sem="empty", value=empty_sem)

        elif op == "PRODUCE":
            item = item_seq
            item_seq += 1
            buffer.append(item)
            th.completed_iterations += 1
            step_info["item"] = item
            log.emit("ITEM_PRODUCED", f"{current_tid} produced item #{item} (buffer: {buffer}).",
                     time=time_tick, tid=current_tid, item=item, buffer_len=len(buffer))

        elif op == "CONSUME":
            if buffer:
                item = buffer.pop(0)
                th.completed_iterations += 1
                step_info["item"] = item
                log.emit("ITEM_CONSUMED", f"{current_tid} consumed item #{item} (buffer: {buffer}).",
                         time=time_tick, tid=current_tid, item=item, buffer_len=len(buffer))

        # Check termination
        if th.program_counter >= len(th.instructions):
            th.state = "TERMINATED"
            log.emit("THREAD_TERMINATED", f"{current_tid} completed all instructions.",
                     time=time_tick, tid=current_tid)

        step_records.append(step_info)

    expected_val = (
        config.threads * config.iterations
        if config.scenario in ("race_condition", "mutex_counter")
        else sum(th.completed_iterations for th in threads.values() if th.role == "producer")
    )
    actual_val = counter if config.scenario in ("race_condition", "mutex_counter") else len(buffer)

    metrics = {
        "total_steps": len(step_records),
        "context_switches": context_switches,
        "lost_updates": lost_updates,
        "deadlock_detected": deadlock_detected,
        "expected_value": expected_val,
        "actual_value": actual_val,
        "race_condition_occurred": lost_updates > 0 or (config.scenario == "race_condition" and actual_val < expected_val),
    }

    log.emit(
        "SIMULATION_COMPLETED",
        f"Simulation finished after {len(step_records)} steps. "
        + ("Race condition observed (lost updates)!" if metrics["race_condition_occurred"] else "No race condition."),
        time=time_tick,
        metrics=metrics,
    )

    final_threads = {
        t: {
            "tid": th.tid,
            "role": th.role,
            "state": th.state,
            "completed_iterations": th.completed_iterations,
            "local_reg": th.local_reg,
            "blocked_on": th.blocked_on,
        }
        for t, th in threads.items()
    }

    return SimulationResult(
        module=MODULE,
        algorithm=config.scenario,
        input_summary={
            "scenario": config.scenario,
            "threads": config.threads,
            "iterations": config.iterations,
            "schedule_mode": config.schedule_mode,
            "buffer_size": config.buffer_size if config.scenario == "bounded_buffer" else None,
            "invert_buffer_locks": config.invert_buffer_locks,
        },
        events=log.to_list(),
        metrics=metrics,
        final_state={
            "counter": counter,
            "buffer": buffer,
            "threads": final_threads,
            "steps": step_records,
            "mutex_holder": mutex_holder,
        },
        notes=[
            "Micro-steps (READ, COMPUTE, WRITE, LOCK, UNLOCK) expose atomicity boundaries.",
            "Preemptive scheduling highlights non-deterministic interleavings and race windows.",
        ],
    )
