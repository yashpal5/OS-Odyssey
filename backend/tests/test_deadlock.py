"""Deadlock management tests (DL-01, DL-02, DL-03: Banker's safety and detection)."""

import pytest

from app.core.errors import DomainConstraintError
from app.simulations.deadlock import (
    DeadlockState,
    simulate_bankers_safety,
    simulate_deadlock_detection,
)


def test_dl01_bankers_safe_state():
    """DL-01 from Test Matrix: Known safe state produces correct safe sequence."""
    state = DeadlockState(
        process_ids=["P0", "P1", "P2", "P3", "P4"],
        resource_types=["A", "B", "C"],
        available=[3, 3, 2],
        allocation=[
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2],
        ],
        maximum=[
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3],
        ],
    )
    res = simulate_bankers_safety(state)
    assert res.metrics["is_safe"] is True
    # Safe sequence exists: P1 is satisfied first
    seq = res.metrics["safe_sequence"]
    assert len(seq) == 5
    assert seq[0] == "P1"
    # Need matrix computation verified
    need = res.final_state["need_matrix"]
    assert need[0] == [7, 4, 3]
    assert need[1] == [1, 2, 2]
    assert need[2] == [6, 0, 0]


def test_dl02_bankers_unsafe_state():
    """DL-02 from Test Matrix: State with no safe sequence returns is_safe=False."""
    state = DeadlockState(
        process_ids=["P0", "P1"],
        resource_types=["A", "B"],
        available=[0, 0],
        allocation=[[1, 0], [0, 1]],
        maximum=[[2, 2], [2, 2]],
    )
    res = simulate_bankers_safety(state)
    assert res.metrics["is_safe"] is False
    assert res.metrics["safe_sequence"] == []
    assert set(res.metrics["unfinished_processes"]) == {"P0", "P1"}


def test_dl03_matrix_dimension_mismatch():
    """DL-03: Dimension mismatch rejected with domain validation error."""
    state = DeadlockState(
        process_ids=["P0", "P1"],
        resource_types=["A", "B"],
        available=[1, 1],
        allocation=[[1, 0]],  # Only 1 row for 2 processes!
        maximum=[[2, 2], [2, 2]],
    )
    with pytest.raises(DomainConstraintError) as exc:
        simulate_bankers_safety(state)
    assert "allocation" in [d["field"] for d in exc.value.details]


def test_deadlock_detection_detects_deadlocked_processes():
    state = DeadlockState(
        process_ids=["P0", "P1", "P2"],
        resource_types=["A", "B"],
        available=[0, 0],
        allocation=[[0, 1], [1, 0], [0, 1]],
        request=[[1, 0], [0, 1], [1, 0]],
    )
    res = simulate_deadlock_detection(state)
    assert res.metrics["is_deadlocked"] is True
    assert set(res.metrics["deadlocked_processes"]) == {"P0", "P1", "P2"}


def test_deadlock_detection_unblocks_available():
    state = DeadlockState(
        process_ids=["P0", "P1"],
        resource_types=["A"],
        available=[1],
        allocation=[[1], [0]],
        request=[[0], [1]],
    )
    res = simulate_deadlock_detection(state)
    assert res.metrics["is_deadlocked"] is False
    assert res.metrics["deadlocked_processes"] == []
