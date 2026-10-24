"""Page replacement correctness tests (PAGE-01, PAGE-02, PAGE-03, Belady's)."""

import pytest

from app.core.errors import DomainConstraintError
from app.simulations.memory import (
    PageReplacementConfig,
    simulate_page_replacement,
)


def test_page01_fifo_basic():
    """PAGE-01 from Test Matrix: Reference [1, 2, 3, 1, 4], 3 frames."""
    refs = [1, 2, 3, 1, 4]
    res = simulate_page_replacement(refs, PageReplacementConfig("fifo", 3))

    assert res.metrics["page_faults"] == 4
    assert res.metrics["page_hits"] == 1
    assert res.metrics["fault_rate"] == 0.8
    assert res.final_state["final_frames"] == ["4", "2", "3"]


def test_page02_lru_resident_victim():
    """PAGE-02 from Test Matrix: Least recently used resident page is victim."""
    # [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1] - Silberschatz textbook
    refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
    res = simulate_page_replacement(refs, PageReplacementConfig("lru", 3))
    # Known textbook result: 12 faults for LRU
    assert res.metrics["page_faults"] == 12


def test_optimal_replaces_furthest_future_use():
    # Silberschatz textbook example on 3 frames -> 9 faults
    refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
    res = simulate_page_replacement(refs, PageReplacementConfig("optimal", 3))
    assert res.metrics["page_faults"] == 9
    assert res.metrics["page_hits"] == 11


def test_page03_invalid_frame_count():
    with pytest.raises(DomainConstraintError) as exc:
        simulate_page_replacement([1, 2, 3], PageReplacementConfig("fifo", 0))
    assert "frame_count" in [d["field"] for d in exc.value.details]


def test_empty_reference_string():
    with pytest.raises(DomainConstraintError) as exc:
        simulate_page_replacement([], PageReplacementConfig("fifo", 3))
    assert "reference_string" in [d["field"] for d in exc.value.details]
