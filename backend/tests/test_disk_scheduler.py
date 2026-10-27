"""Unit tests for the disk scheduling simulation engine."""

import pytest

from backend.app.core.errors import DomainConstraintError, InputLimitExceededError
from backend.app.simulations.disk.scheduler import (
    DiskConfig,
    simulate,
)

SAMPLE_QUEUE = [98, 183, 37, 122, 14, 124, 65, 67]
HEAD = 53


def test_fcfs_textbook_case():
    config = DiskConfig(algorithm="fcfs", head=HEAD, disk_min=0, disk_max=199)
    res = simulate(SAMPLE_QUEUE, config)

    assert res.metrics["total_head_movement"] == 640
    assert res.metrics["service_order"] == SAMPLE_QUEUE
    assert res.final_state["final_head"] == 67
    assert len(res.events) > 0


def test_sstf_textbook_case():
    config = DiskConfig(algorithm="sstf", head=HEAD, disk_min=0, disk_max=199)
    res = simulate(SAMPLE_QUEUE, config)

    assert res.metrics["total_head_movement"] == 236
    assert res.metrics["service_order"] == [65, 67, 37, 14, 98, 122, 124, 183]


def test_sstf_tie_breaking():
    # Head at 50, requests at 40 and 60 (both distance 10).
    # Convention: lower cylinder first (40).
    config = DiskConfig(algorithm="sstf", head=50, disk_min=0, disk_max=100)
    res = simulate([60, 40], config)
    assert res.metrics["service_order"] == [40, 60]


def test_scan_textbook_case():
    config = DiskConfig(algorithm="scan", head=HEAD, disk_min=0, disk_max=199, direction="up")
    res = simulate(SAMPLE_QUEUE, config)

    assert res.metrics["total_head_movement"] == 331
    assert res.metrics["service_order"] == [65, 67, 98, 122, 124, 183, 37, 14]
    # Path should include hitting track 199
    assert 199 in res.final_state["path"]


def test_scan_no_requests_behind_does_not_hit_endpoint():
    # Head at 50, direction up, requests at 60, 70, 80 (none behind 50)
    config = DiskConfig(algorithm="scan", head=50, disk_min=0, disk_max=100, direction="up")
    res = simulate([60, 70, 80], config)
    assert res.metrics["total_head_movement"] == 30
    assert 100 not in res.final_state["path"]


def test_look_textbook_case():
    config = DiskConfig(algorithm="look", head=HEAD, disk_min=0, disk_max=199, direction="up")
    res = simulate(SAMPLE_QUEUE, config)

    assert res.metrics["total_head_movement"] == 299
    assert res.metrics["service_order"] == [65, 67, 98, 122, 124, 183, 37, 14]
    assert 199 not in res.final_state["path"]


def test_c_scan_textbook_case():
    config = DiskConfig(algorithm="c_scan", head=HEAD, disk_min=0, disk_max=199, direction="up", count_wraparound=True)
    res = simulate(SAMPLE_QUEUE, config)

    assert res.metrics["total_head_movement"] == 382
    assert res.metrics["service_order"] == [65, 67, 98, 122, 124, 183, 14, 37]
    assert res.metrics["wraparounds"] == 1


def test_c_look_textbook_case():
    config = DiskConfig(algorithm="c_look", head=HEAD, disk_min=0, disk_max=199, direction="up", count_wraparound=True)
    res = simulate(SAMPLE_QUEUE, config)

    assert res.metrics["total_head_movement"] == 322
    assert res.metrics["service_order"] == [65, 67, 98, 122, 124, 183, 14, 37]
    assert res.metrics["wraparounds"] == 1


def test_duplicate_requests_serviced():
    config = DiskConfig(algorithm="fcfs", head=10, disk_min=0, disk_max=100)
    res = simulate([20, 20, 30], config)
    assert res.metrics["total_head_movement"] == 20  # |20-10| + |20-20| + |30-20| = 10 + 0 + 10 = 20
    assert len(res.metrics["service_order"]) == 3


def test_validation_errors():
    with pytest.raises(DomainConstraintError):
        simulate([], DiskConfig(algorithm="fcfs", head=10))

    with pytest.raises(DomainConstraintError):
        simulate([10], DiskConfig(algorithm="scan", head=10, direction=None))

    with pytest.raises(DomainConstraintError):
        simulate([10], DiskConfig(algorithm="unknown", head=10))

    with pytest.raises(DomainConstraintError):
        simulate([250], DiskConfig(algorithm="fcfs", head=10, disk_min=0, disk_max=199))

    with pytest.raises(DomainConstraintError):
        simulate([10], DiskConfig(algorithm="fcfs", head=10, disk_min=100, disk_max=50))
