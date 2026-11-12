"""CLI integration (CLI-01): the CLI must use the same engine as the API."""

import json
import subprocess
import sys

from fastapi.testclient import TestClient

from app.cli import main
from app.main import app

from .conftest import BACKEND, SAMPLES

LAUNCHER = BACKEND / "odyssey_cli.py"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(LAUNCHER), *args], capture_output=True, text=True, timeout=60)


def test_cli01_same_metrics_as_api():
    sample = SAMPLES / "cpu-basic.json"
    proc = run_cli("cpu-schedule", "--algorithm", "round-robin", "--input", str(sample), "--json")
    assert proc.returncode == 0, proc.stderr
    cli_result = json.loads(proc.stdout)

    payload = {k: v for k, v in json.loads(sample.read_text()).items() if k not in ("description", "module")}
    api_result = TestClient(app).post("/api/v1/simulations/cpu-scheduling", json=payload).json()

    assert cli_result["schema_version"] == api_result["schema_version"]
    assert cli_result["metrics"] == api_result["metrics"]
    assert cli_result["final_state"] == api_result["final_state"]


def test_cli_human_output(capsys):
    assert main(["cpu-schedule", "--input", str(SAMPLES / "cpu-preemption.json")]) == 0
    out = capsys.readouterr().out
    assert "Shortest Remaining Time First" in out
    assert "Average waiting: 6.5" in out


def test_cli_compare_defaults_to_applicable_algorithms(capsys):
    assert main(["compare", "--input", str(SAMPLES / "cpu-idle-gap.json"), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    # No quantum and no priorities in this file -> RR and priority algorithms are skipped.
    assert data["algorithms"] == ["fcfs", "sjf", "srtf"]


def test_cli_invalid_input_exit_code(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"processes": [{"pid": "P1", "arrival_time": 0, "burst_time": 0}]}))
    assert main(["cpu-schedule", "--algorithm", "fcfs", "--input", str(bad), "--json"]) == 2
    err = json.loads(capsys.readouterr().out)["error"]
    assert err["code"] == "INVALID_INPUT"


def test_cli_missing_file(capsys):
    assert main(["cpu-schedule", "--algorithm", "fcfs", "--input", "nope.json"]) == 2
    assert "not found" in capsys.readouterr().err


def test_cli_syllabus(capsys):
    assert main(["syllabus", "--unit", "1"]) == 0
    out = capsys.readouterr().out
    assert "UNIT 01" in out and "UNIT 02" not in out


def test_cli_disk_schedule(tmp_path, capsys):
    f = tmp_path / "disk.json"
    f.write_text(json.dumps({"algorithm": "sstf", "head": 53, "requests": [98, 183, 37, 122, 14, 124, 65, 67]}))
    assert main(["disk-schedule", "--input", str(f)]) == 0
    out = capsys.readouterr().out
    assert "Total Head Movement: 236" in out
    assert "Shortest Seek Time First" in out


def test_cli_sync_run(capsys):
    assert main(["sync-run", "--scenario", "race_condition", "--threads", "2", "--iterations", "2"]) == 0
    out = capsys.readouterr().out
    assert "Synchronization Laboratory" in out
    assert "Total Micro-steps:" in out


def test_cli_linux_probe(capsys):
    assert main(["linux-probe", "--experiment", "cpu_info"]) == 0
    out = capsys.readouterr().out
    assert "Linux Experimentation · cpu_info" in out
    assert "Architecture:" in out


def test_cli_quiz(capsys):
    assert main(["quiz", "--unit", "1", "--limit", "2"]) == 0
    out = capsys.readouterr().out
    assert "Quiz Bank (Unit 1)" in out


def test_cli_sample_workloads_disk_and_sync(capsys):
    assert main(["disk-schedule", "--input", str(SAMPLES / "disk-basic.json")]) == 0
    out = capsys.readouterr().out
    assert "Total Head Movement: 236" in out

    assert main(["sync-run", "--input", str(SAMPLES / "sync-basic.json")]) == 0
    out = capsys.readouterr().out
    assert "race_condition" in out
    assert "Race Condition: YES" in out

    assert main(["sync-run", "--input", str(SAMPLES / "sync-bounded.json")]) == 0
    out = capsys.readouterr().out
    assert "bounded_buffer" in out
