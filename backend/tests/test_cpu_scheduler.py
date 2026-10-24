"""CPU scheduling correctness (Testing doc §3 'CPU scheduling', matrix CPU-01..04).

Every expected value below was worked by hand before being encoded.
"""

import itertools
import random

import pytest

from app.core.errors import DomainConstraintError, InputLimitExceededError
from app.simulations.cpu import ALGORITHMS, NEEDS_PRIORITY, CpuConfig, Process, simulate


def P(pid, arrival, burst, priority=None):
    return Process(pid, arrival, burst, priority)


def gantt(result):
    return [(s["pid"], s["start"], s["end"]) for s in result.final_state["gantt"]]


def per(result, key):
    return {r["pid"]: r[key] for r in result.metrics["per_process"]}


BASIC = [P("P1", 0, 5), P("P2", 1, 3), P("P3", 2, 1)]
TEXTBOOK = [P("P1", 0, 8), P("P2", 1, 4), P("P3", 2, 9), P("P4", 3, 5)]
PRIORITY = [P("P1", 0, 10, 3), P("P2", 0, 1, 1), P("P3", 0, 2, 4), P("P4", 0, 1, 5), P("P5", 0, 5, 2)]


# ---------------------------------------------------------------- hand-verified

def test_cpu01_fcfs_staggered_arrivals():
    r = simulate(BASIC, CpuConfig("fcfs"))
    assert gantt(r) == [("P1", 0, 5), ("P2", 5, 8), ("P3", 8, 9)]
    assert per(r, "completion_time") == {"P1": 5, "P2": 8, "P3": 9}
    assert per(r, "turnaround_time") == {"P1": 5, "P2": 7, "P3": 7}
    assert per(r, "waiting_time") == {"P1": 0, "P2": 4, "P3": 6}
    assert per(r, "response_time") == {"P1": 0, "P2": 4, "P3": 6}
    assert r.metrics["averages"]["waiting_time"] == pytest.approx(10 / 3, abs=1e-4)


def test_sjf_non_preemptive_textbook():
    r = simulate(TEXTBOOK, CpuConfig("sjf"))
    assert gantt(r) == [("P1", 0, 8), ("P2", 8, 12), ("P4", 12, 17), ("P3", 17, 26)]
    assert r.metrics["averages"]["waiting_time"] == 7.75


def test_cpu02_srtf_preempts_long_process():
    r = simulate(TEXTBOOK, CpuConfig("srtf"))
    assert gantt(r) == [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10), ("P1", 10, 17), ("P3", 17, 26)]
    assert per(r, "waiting_time") == {"P1": 9, "P2": 0, "P3": 15, "P4": 2}
    assert r.metrics["averages"]["waiting_time"] == 6.5
    preempted = [e for e in r.events if e["type"] == "PROCESS_PREEMPTED"]
    assert [(e["entity_id"], e["time"]) for e in preempted] == [("P1", 1)]
    assert preempted[0]["payload"]["reason"] == "shorter_remaining_time"


def test_round_robin_quantum_2_ordering():
    # At t=2 P3 arrives and P1's quantum expires: P3 must be queued before P1.
    r = simulate(BASIC, CpuConfig("round_robin", quantum=2))
    assert gantt(r) == [("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5), ("P1", 5, 7), ("P2", 7, 8), ("P1", 8, 9)]
    assert per(r, "completion_time") == {"P1": 9, "P2": 8, "P3": 5}
    assert per(r, "waiting_time") == {"P1": 4, "P2": 4, "P3": 2}
    assert per(r, "response_time") == {"P1": 0, "P2": 1, "P3": 2}
    expiry = next(e for e in r.events if e["type"] == "PROCESS_PREEMPTED")
    assert expiry["payload"]["ready_queue"] == ["P2", "P3", "P1"]


def test_cpu03_rr_no_segment_exceeds_quantum():
    r = simulate(TEXTBOOK, CpuConfig("round_robin", quantum=3))
    for pid, start, end in gantt(r):
        if pid is not None:
            assert end - start <= 3


def test_rr_single_process_renews_quantum_and_splits_segments():
    r = simulate([P("A", 0, 5)], CpuConfig("round_robin", quantum=2))
    assert gantt(r) == [("A", 0, 2), ("A", 2, 4), ("A", 4, 5)]
    assert sum(e["type"] == "QUANTUM_RENEWED" for e in r.events) == 2
    assert r.metrics["context_switches"] == 0


def test_priority_non_preemptive_silberschatz():
    r = simulate(PRIORITY, CpuConfig("priority"))
    assert [g[0] for g in gantt(r)] == ["P2", "P5", "P1", "P3", "P4"]
    assert r.metrics["averages"]["waiting_time"] == 8.2


def test_priority_higher_first_reverses_order():
    r = simulate(PRIORITY, CpuConfig("priority", priority_order="higher_first"))
    assert [g[0] for g in gantt(r)] == ["P4", "P3", "P1", "P5", "P2"]


def test_priority_preemptive():
    procs = [P("P1", 0, 4, 3), P("P2", 1, 2, 1), P("P3", 2, 1, 2)]
    r = simulate(procs, CpuConfig("priority_preemptive"))
    assert gantt(r) == [("P1", 0, 1), ("P2", 1, 3), ("P3", 3, 4), ("P1", 4, 7)]


def test_equal_remaining_time_does_not_preempt():
    r = simulate([P("A", 0, 3), P("B", 1, 2)], CpuConfig("srtf"))
    # At t=1, A has 2 remaining and B has 2: no preemption.
    assert gantt(r) == [("A", 0, 3), ("B", 3, 5)]


def test_tie_break_by_input_order():
    r = simulate([P("Z", 0, 2), P("A", 0, 2)], CpuConfig("fcfs"))
    assert [g[0] for g in gantt(r)] == ["Z", "A"]


def test_idle_gap_is_explicit():
    r = simulate([P("P1", 0, 2), P("P2", 5, 1)], CpuConfig("fcfs"))
    assert gantt(r) == [("P1", 0, 2), (None, 2, 5), ("P2", 5, 6)]
    assert r.metrics["idle_time"] == 3
    assert r.metrics["cpu_utilization"] == 0.5
    assert any(e["type"] == "CPU_IDLE" and e["payload"]["until"] == 5 for e in r.events)


def test_late_first_arrival_measures_from_first_arrival():
    r = simulate([P("P1", 4, 2)], CpuConfig("fcfs"))
    assert gantt(r) == [(None, 0, 4), ("P1", 4, 6)]
    assert r.metrics["makespan"] == 2
    assert r.metrics["cpu_utilization"] == 1.0


# ---------------------------------------------------------------- invariants

def _check_invariants(procs, result):
    by_pid = {p.pid: p for p in procs}
    segs = gantt(result)
    # Contiguous, non-overlapping timeline.
    for (_, _, e1), (_, s2, _) in itertools.pairwise(segs):
        assert e1 == s2
    executed = {p.pid: 0 for p in procs}
    for pid, s, e in segs:
        assert e > s
        if pid is not None:
            assert s >= by_pid[pid].arrival_time, "ran before arrival"
            executed[pid] += e - s
    assert executed == {p.pid: p.burst_time for p in procs}, "burst not fully executed"
    for row in result.metrics["per_process"]:
        p = by_pid[row["pid"]]
        assert row["completion_time"] >= p.arrival_time + p.burst_time
        assert row["turnaround_time"] == row["completion_time"] - p.arrival_time
        assert row["waiting_time"] == row["turnaround_time"] - p.burst_time
        assert row["response_time"] == row["first_start"] - p.arrival_time
        assert 0 <= row["response_time"] <= row["waiting_time"]
    seqs = [e["seq"] for e in result.events]
    assert seqs == list(range(1, len(seqs) + 1))
    times = [e["time"] for e in result.events]
    assert times == sorted(times)


@pytest.mark.parametrize("seed", range(40))
@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_invariants_on_random_workloads(seed, algorithm):
    rng = random.Random(seed)
    procs = [
        P(f"P{i}", rng.randint(0, 15), rng.randint(1, 8), rng.randint(0, 5))
        for i in range(rng.randint(1, 8))
    ]
    result = simulate(procs, CpuConfig(algorithm, quantum=rng.randint(1, 4)))
    _check_invariants(procs, result)


def test_srtf_never_worse_than_others_on_avg_waiting():
    rng = random.Random(7)
    for _ in range(30):
        procs = [P(f"P{i}", rng.randint(0, 10), rng.randint(1, 9)) for i in range(6)]
        srtf = simulate(procs, CpuConfig("srtf")).metrics["averages"]["waiting_time"]
        for algo in ("fcfs", "sjf", "round_robin"):
            other = simulate(procs, CpuConfig(algo, quantum=2)).metrics["averages"]["waiting_time"]
            assert srtf <= other + 1e-9


def test_deterministic_reruns():
    a = simulate(TEXTBOOK, CpuConfig("round_robin", quantum=2))
    b = simulate(TEXTBOOK, CpuConfig("round_robin", quantum=2))
    assert a.events == b.events and a.metrics == b.metrics and a.run_id != b.run_id


# ---------------------------------------------------------------- CPU-04 validation

@pytest.mark.parametrize(
    "procs, config, field",
    [
        ([P("P1", -1, 3)], CpuConfig("fcfs"), "processes.0.arrival_time"),
        ([P("P1", 0, 0)], CpuConfig("fcfs"), "processes.0.burst_time"),
        ([P("P1", 0, -2)], CpuConfig("fcfs"), "processes.0.burst_time"),
        ([P("P1", 0, 1), P("P1", 1, 1)], CpuConfig("fcfs"), "processes.1.pid"),
        ([P("P1", 0, 1)], CpuConfig("round_robin"), "quantum"),
        ([P("P1", 0, 1)], CpuConfig("round_robin", quantum=0), "quantum"),
        ([P("P1", 0, 1)], CpuConfig("priority"), "processes.0.priority"),
        ([P("P1", 0, 1)], CpuConfig("lottery"), "algorithm"),
        ([], CpuConfig("fcfs"), "processes"),
    ],
)
def test_cpu04_invalid_inputs_rejected(procs, config, field):
    with pytest.raises(DomainConstraintError) as info:
        simulate(procs, config)
    assert field in [d["field"] for d in info.value.details]


def test_too_many_processes_hits_limit():
    procs = [P(f"P{i}", 0, 1) for i in range(51)]
    with pytest.raises(InputLimitExceededError):
        simulate(procs, CpuConfig("fcfs"))


def test_event_cap_enforced():
    with pytest.raises(InputLimitExceededError):
        simulate(TEXTBOOK, CpuConfig("fcfs"), max_events=3)


def test_boundary_values_accepted():
    procs = [P("P1", 0, 1, 0), P("P2", 1000, 100, 999)]
    for algo in ALGORITHMS:
        r = simulate(procs, CpuConfig(algo, quantum=100))
        assert gantt(r) == [("P1", 0, 1), (None, 1, 1000), ("P2", 1000, 1100)]
