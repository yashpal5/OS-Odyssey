"""Memory allocation correctness tests (Testing doc MEM-01, domain constraints)."""

import pytest

from app.core.errors import DomainConstraintError, InputLimitExceededError
from app.simulations.memory import (
    ALLOCATION_ALGORITHMS,
    Block,
    MemoryAllocationConfig,
    MemoryProcess,
    simulate_allocation,
)


def B(bid, size):
    return Block(bid, size)


def P(pid, size):
    return MemoryProcess(pid, size)


def test_mem01_first_fit_matrix():
    """MEM-01 from Test Matrix: Blocks [100, 500, 200], Requests [90, 210]."""
    blocks = [B("B1", 100), B("B2", 500), B("B3", 200)]
    procs = [P("P1", 90), P("P2", 210)]

    res = simulate_allocation(blocks, procs, MemoryAllocationConfig("first_fit"))
    assignments = res.final_state["assignments"]

    # P1 (90) goes to B1 (10 remaining)
    assert assignments[0] == {
        "pid": "P1",
        "process_size": 90,
        "allocated": True,
        "block_id": "B1",
        "remaining_block_size": 10,
    }
    # P2 (210) goes to B2 (290 remaining)
    assert assignments[1] == {
        "pid": "P2",
        "process_size": 210,
        "allocated": True,
        "block_id": "B2",
        "remaining_block_size": 290,
    }

    assert res.metrics["processes_allocated"] == 2
    assert res.metrics["processes_failed"] == 0
    assert res.metrics["total_free"] == 10 + 290 + 200
    assert res.metrics["memory_utilization"] == pytest.approx(300 / 800)


def test_best_fit_picks_smallest_adequate_hole():
    blocks = [B("B1", 100), B("B2", 500), B("B3", 200), B("B4", 300)]
    procs = [P("P1", 212)]

    res = simulate_allocation(blocks, procs, MemoryAllocationConfig("best_fit"))
    a = res.final_state["assignments"][0]
    # Smallest hole >= 212 is B4 (300)
    assert a["block_id"] == "B4"
    assert a["remaining_block_size"] == 88


def test_worst_fit_picks_largest_hole():
    blocks = [B("B1", 100), B("B2", 500), B("B3", 200), B("B4", 300)]
    procs = [P("P1", 212)]

    res = simulate_allocation(blocks, procs, MemoryAllocationConfig("worst_fit"))
    a = res.final_state["assignments"][0]
    # Largest hole is B2 (500)
    assert a["block_id"] == "B2"
    assert a["remaining_block_size"] == 288


def test_external_fragmentation_detection():
    # 2 blocks of 100 (total 200 free). Process requests 150. Cannot be allocated.
    blocks = [B("B1", 100), B("B2", 100)]
    procs = [P("P1", 150)]

    res = simulate_allocation(blocks, procs, MemoryAllocationConfig("first_fit"))
    a = res.final_state["assignments"][0]
    assert not a["allocated"]
    assert res.metrics["external_fragmentation"] == 200
    failed_event = [e for e in res.events if e["type"] == "ALLOCATION_FAILED"][0]
    assert failed_event["payload"]["reason"] == "external_fragmentation"


@pytest.mark.parametrize(
    "blocks, procs, config, field",
    [
        ([B("B1", 0)], [P("P1", 50)], MemoryAllocationConfig("first_fit"), "blocks.0.size"),
        ([B("B1", 100)], [P("P1", -10)], MemoryAllocationConfig("first_fit"), "processes.0.size"),
        ([B("B1", 100), B("B1", 200)], [P("P1", 50)], MemoryAllocationConfig("first_fit"), "blocks.1.block_id"),
        ([B("B1", 100)], [P("P1", 50), P("P1", 20)], MemoryAllocationConfig("first_fit"), "processes.1.pid"),
        ([B("B1", 100)], [P("P1", 50)], MemoryAllocationConfig("unknown"), "algorithm"),
    ],
)
def test_allocation_validation_errors(blocks, procs, config, field):
    with pytest.raises(DomainConstraintError) as exc:
        simulate_allocation(blocks, procs, config)
    assert any(d["field"] == field for d in exc.value.details)
