"""Unit tests for the safe Linux experiment adapter."""

import pytest

from backend.app.core.errors import DomainConstraintError
from backend.app.linux_lab.adapter import get_available_experiments, run_experiment


def test_get_available_experiments():
    exps = get_available_experiments()
    assert len(exps) >= 5
    ids = [e.id for e in exps]
    assert "process_tree" in ids
    assert "memory_stats" in ids
    assert "cpu_info" in ids
    assert "file_descriptors" in ids
    assert "disk_usage" in ids


def test_run_cpu_info():
    res = run_experiment("cpu_info")
    assert res.exit_code == 0
    assert "Architecture:" in res.stdout
    assert "cpu_count" in res.parsed_data
    assert res.parsed_data["cpu_count"] >= 1


def test_run_memory_stats():
    res = run_experiment("memory_stats", {"unit": "MB"})
    assert res.exit_code == 0
    assert "MemTotal:" in res.stdout
    assert "MB" in res.stdout
    assert res.parsed_data["unit"] == "MB"
    assert res.parsed_data["total"] > 0


def test_run_process_tree():
    res = run_experiment("process_tree", {"limit": 5})
    assert res.exit_code == 0
    assert "PID" in res.stdout
    assert "COMMAND" in res.stdout
    assert len(res.parsed_data["processes"]) <= 5


def test_run_file_descriptors():
    res = run_experiment("file_descriptors")
    assert res.exit_code == 0
    assert "stdin" in res.stdout
    assert "stdout" in res.stdout
    assert res.parsed_data["total_open"] >= 3


def test_run_disk_usage():
    res = run_experiment("disk_usage")
    assert res.exit_code == 0
    assert "/dev/root" in res.stdout
    assert res.parsed_data["total_gb"] > 0


def test_security_rejections():
    # Unknown experiment
    with pytest.raises(DomainConstraintError):
        run_experiment("rm_rf_slash")

    # Unsupported parameter injection
    with pytest.raises(DomainConstraintError):
        run_experiment("cpu_info", {"malicious_param": "; drop table"})

    # Invalid parameter value
    with pytest.raises(DomainConstraintError):
        run_experiment("memory_stats", {"unit": "TERABYTE"})

    with pytest.raises(DomainConstraintError):
        run_experiment("process_tree", {"limit": 9999})
