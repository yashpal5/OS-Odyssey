"""Unit tests for the synchronization lab simulation engine."""

import pytest

from backend.app.core.errors import DomainConstraintError
from backend.app.simulations.synchronization import (
    SyncConfig,
    simulate_synchronization,
)


def test_race_condition_lost_update():
    # 2 threads, 2 iterations each -> expected 4
    # Preemptive interleaving should cause a race condition
    config = SyncConfig(scenario="race_condition", threads=2, iterations=2, schedule_mode="preemptive")
    res = simulate_synchronization(config)

    assert res.metrics["expected_value"] == 4
    assert res.metrics["race_condition_occurred"] is True
    assert res.metrics["lost_updates"] > 0
    assert res.final_state["counter"] < 4


def test_race_condition_cooperative_no_loss():
    # Cooperative execution executes thread 1 to completion, then thread 2 -> no lost updates
    config = SyncConfig(scenario="race_condition", threads=2, iterations=2, schedule_mode="cooperative")
    res = simulate_synchronization(config)

    assert res.metrics["expected_value"] == 4
    assert res.metrics["actual_value"] == 4
    assert res.metrics["race_condition_occurred"] is False
    assert res.metrics["lost_updates"] == 0
    assert res.final_state["counter"] == 4


def test_mutex_counter_mutual_exclusion():
    # Even under preemptive scheduling, mutex guarantees serial access and no lost updates
    config = SyncConfig(scenario="mutex_counter", threads=3, iterations=3, schedule_mode="preemptive")
    res = simulate_synchronization(config)

    assert res.metrics["expected_value"] == 9
    assert res.metrics["actual_value"] == 9
    assert res.metrics["lost_updates"] == 0
    assert res.metrics["race_condition_occurred"] is False
    assert res.final_state["counter"] == 9


def test_bounded_buffer_normal():
    # 2 producers, 2 consumers, 2 iterations each, buffer size 2
    config = SyncConfig(scenario="bounded_buffer", threads=4, iterations=2, buffer_size=2)
    res = simulate_synchronization(config)

    assert res.metrics["deadlock_detected"] is False
    # All items produced and consumed or in buffer within bounds
    assert 0 <= len(res.final_state["buffer"]) <= 2


def test_bounded_buffer_deadlock_on_inverted_locks():
    # When buffer locks are inverted (wait(mutex) before wait(empty)) and consumer is blocked,
    # producer can acquire mutex when buffer is full, blocking on wait(empty) while holding mutex!
    # Consumer tries to acquire mutex to consume, but producer holds it -> classic deadlock.
    # We can use a custom schedule or preemptive to trigger it deterministically.
    custom_sched = [
        "P1", "P1", "P1",  # P1 wait(mutex), wait(empty), produce #1
        "P1", "P1",        # P1 signal(mutex), signal(full)
        "P1", "P1", "P1",  # P1 wait(mutex), wait(empty), produce #2 (buffer full at 2)
        "P1", "P1",        # P1 signal(mutex), signal(full)
        "P1",              # P1 wait(mutex) [ACQUIRED]
        "P1",              # P1 wait(empty) [BLOCKED! Holds mutex, waits empty]
        "C1",              # C1 wait(mutex) [BLOCKED! Waits for mutex held by P1]
    ]
    config = SyncConfig(
        scenario="bounded_buffer",
        threads=2,
        iterations=3,
        buffer_size=2,
        schedule_mode="custom",
        custom_schedule=custom_sched,
        invert_buffer_locks=True,
    )
    res = simulate_synchronization(config)
    assert res.metrics["deadlock_detected"] is True


def test_sync_validation():
    with pytest.raises(DomainConstraintError):
        simulate_synchronization(SyncConfig(scenario="invalid_scenario"))  # type: ignore

    with pytest.raises(DomainConstraintError):
        simulate_synchronization(SyncConfig(scenario="race_condition", threads=1))

    with pytest.raises(DomainConstraintError):
        simulate_synchronization(SyncConfig(scenario="race_condition", iterations=0))

    with pytest.raises(DomainConstraintError):
        simulate_synchronization(SyncConfig(scenario="race_condition", schedule_mode="custom", custom_schedule=[]))
