"""API contract tests (API-01, error mapping, exports)."""

import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.runner import run_cpu

client = TestClient(app)

RR_REQUEST = {
    "algorithm": "round_robin",
    "quantum": 2,
    "processes": [
        {"pid": "P1", "arrival_time": 0, "burst_time": 5},
        {"pid": "P2", "arrival_time": 1, "burst_time": 3},
        {"pid": "P3", "arrival_time": 2, "burst_time": 1},
    ],
}


def test_health():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["schema_version"] == "1.0"
    assert body["modules"]["cpu-scheduling"] == "available"


def test_api01_cpu_contract():
    r = client.post("/api/v1/simulations/cpu-scheduling", json=RR_REQUEST)
    assert r.status_code == 200
    body = r.json()
    for key in ("schema_version", "run_id", "module", "algorithm", "events", "metrics", "final_state", "warnings"):
        assert key in body
    assert body["module"] == "cpu_scheduling"
    assert body["metrics"]["averages"]["waiting_time"] == pytest.approx(10 / 3, abs=1e-4)
    assert body["final_state"]["gantt"][0] == {"pid": "P1", "start": 0, "end": 2, "idle": False}


def test_api_matches_direct_engine_call():
    api = client.post("/api/v1/simulations/cpu-scheduling", json=RR_REQUEST).json()
    direct = run_cpu(RR_REQUEST, source="test")
    assert api["metrics"] == direct["metrics"]
    assert api["events"] == direct["events"]


@pytest.mark.parametrize(
    "mutate, status, code, field",
    [
        (lambda b: b["processes"][0].update(burst_time=0), 400, "INVALID_INPUT", "processes.0.burst_time"),
        (lambda b: b["processes"][0].update(arrival_time=-1), 400, "INVALID_INPUT", "processes.0.arrival_time"),
        (lambda b: b["processes"][0].update(arrival_time="3"), 400, "INVALID_INPUT", "processes.0.arrival_time"),
        (lambda b: b.update(quantum=0), 400, "INVALID_INPUT", "quantum"),
        (lambda b: b.update(algorithm="lottery"), 400, "INVALID_INPUT", "algorithm"),
        (lambda b: b.update(processes=[]), 400, "INVALID_INPUT", "processes"),
        (lambda b: b.update(command="rm -rf /"), 400, "INVALID_INPUT", "command"),
        (lambda b: b.pop("quantum"), 422, "DOMAIN_CONSTRAINT_VIOLATION", "quantum"),
        (lambda b: b["processes"][1].update(pid="P1"), 422, "DOMAIN_CONSTRAINT_VIOLATION", "processes.1.pid"),
        (lambda b: b.update(algorithm="priority"), 422, "DOMAIN_CONSTRAINT_VIOLATION", "processes.0.priority"),
    ],
)
def test_cpu_validation_errors(mutate, status, code, field):
    import copy

    body = copy.deepcopy(RR_REQUEST)
    mutate(body)
    r = client.post("/api/v1/simulations/cpu-scheduling", json=body)
    assert r.status_code == status, r.text
    err = r.json()["error"]
    assert err["code"] == code
    assert field in [d["field"] for d in err["details"]]
    assert "Traceback" not in r.text


def test_input_limit_returns_413():
    body = {"algorithm": "fcfs", "processes": [{"pid": f"P{i}", "arrival_time": 0, "burst_time": 1} for i in range(51)]}
    r = client.post("/api/v1/simulations/cpu-scheduling", json=body)
    assert r.status_code == 413
    assert r.json()["error"]["code"] == "INPUT_LIMIT_EXCEEDED"


def test_malformed_json_returns_400():
    r = client.post("/api/v1/simulations/cpu-scheduling", content="{not json",
                    headers={"Content-Type": "application/json"})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "INVALID_INPUT"


def test_compare_reuses_same_workload():
    body = {
        "module": "cpu_scheduling",
        "algorithms": ["fcfs", "sjf", "srtf", "round_robin"],
        "workload": {"quantum": 2, "processes": RR_REQUEST["processes"]},
    }
    r = client.post("/api/v1/simulations/compare", json=body)
    assert r.status_code == 200
    data = r.json()
    assert [row["algorithm"] for row in data["table"]] == body["algorithms"]
    for res in data["results"]:
        assert res["input_summary"]["processes"] == RR_REQUEST["processes"]
    fcfs = next(row for row in data["table"] if row["algorithm"] == "fcfs")
    assert fcfs["averages.waiting_time"] == pytest.approx(10 / 3, abs=1e-4)
    assert data["observations"]


def test_compare_rejects_unknown_algorithm():
    body = {"module": "cpu_scheduling", "algorithms": ["fcfs", "magic"], "workload": {"processes": RR_REQUEST["processes"]}}
    r = client.post("/api/v1/simulations/compare", json=body)
    assert r.status_code == 422


def test_compare_workload_validation_has_prefixed_field():
    body = {"module": "cpu_scheduling", "algorithms": ["fcfs"],
            "workload": {"processes": [{"pid": "P1", "arrival_time": 0, "burst_time": -1}]}}
    r = client.post("/api/v1/simulations/compare", json=body)
    assert r.status_code == 400
    assert r.json()["error"]["details"][0]["field"] == "workload.processes.0.burst_time"


def test_syllabus_lists_four_units():
    r = client.get("/api/v1/syllabus")
    assert r.status_code == 200
    data = r.json()
    assert [u["number"] for u in data["units"]] == [1, 2, 3, 4]
    assert data["coverage"]["topics"] >= 40


def test_topic_detail_and_404():
    r = client.get("/api/v1/syllabus/cpu-scheduling")
    assert r.status_code == 200
    assert r.json()["lab"]["status"] == "available"
    missing = client.get("/api/v1/syllabus/no-such-topic")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"


def test_unknown_route_uses_error_envelope():
    r = client.get("/api/v1/nope")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "NOT_FOUND"


def test_runs_retrieve_and_export():
    run_id = client.post("/api/v1/simulations/cpu-scheduling", json=RR_REQUEST).json()["run_id"]
    assert client.get(f"/api/v1/runs/{run_id}").json()["run_id"] == run_id
    assert client.get("/api/v1/runs").json()["runs"][0]["run_id"] == run_id

    j = client.get(f"/api/v1/runs/{run_id}/export?format=json")
    assert j.status_code == 200 and j.json()["input_summary"]["quantum"] == 2

    c = client.get(f"/api/v1/runs/{run_id}/export?format=csv")
    assert c.status_code == 200 and c.headers["content-type"].startswith("text/csv")
    rows = list(csv.reader(io.StringIO(c.text)))
    assert rows[0][:4] == ["run_id", "module", "algorithm", "pid"]
    assert {r[3] for r in rows[1:4]} == {"P1", "P2", "P3"}

    assert client.get("/api/v1/runs/run_missing").status_code == 404
    assert client.get(f"/api/v1/runs/{run_id}/export?format=xml").status_code == 400


def test_activity_log_records_success_and_failure(isolated_data_dir):
    import json

    client.post("/api/v1/simulations/cpu-scheduling", json=RR_REQUEST)
    client.post("/api/v1/simulations/cpu-scheduling", json={**RR_REQUEST, "quantum": None})
    lines = (isolated_data_dir / "activity" / "activity.jsonl").read_text().splitlines()
    entries = [json.loads(line) for line in lines]
    assert entries[0]["status"] == "success" and entries[0]["run_id"].startswith("run_")
    assert entries[1]["status"] == "failure" and entries[1]["error_code"] == "DOMAIN_CONSTRAINT_VIOLATION"
    assert "processes" not in entries[0]["input_summary"]


def test_api_disk_scheduling():
    payload = {
        "algorithm": "sstf",
        "head": 53,
        "requests": [98, 183, 37, 122, 14, 124, 65, 67],
        "disk_min": 0,
        "disk_max": 199,
    }
    r = client.post("/api/v1/simulations/disk-scheduling", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["module"] == "disk_scheduling"
    assert data["metrics"]["total_head_movement"] == 236
    assert data["metrics"]["service_order"] == [65, 67, 37, 14, 98, 122, 124, 183]


def test_api_synchronization():
    payload = {
        "scenario": "race_condition",
        "threads": 2,
        "iterations": 2,
        "schedule_mode": "preemptive",
    }
    r = client.post("/api/v1/simulations/synchronization", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["module"] == "synchronization"
    assert data["metrics"]["lost_updates"] > 0
    assert data["metrics"]["race_condition_occurred"] is True


def test_api_quizzes():
    r = client.get("/api/v1/quizzes?unit=1&limit=5")
    assert r.status_code == 200
    qs = r.json()
    assert len(qs) >= 3
    q1 = qs[0]
    assert "prompt" in q1
    assert "correct_answer" not in q1  # must not leak

    # Test grading
    grade_req = {
        "submissions": [
            {"question_id": q1["id"], "answer": "dummy_wrong_ans"}
        ]
    }
    r_grade = client.post("/api/v1/quizzes/grade", json=grade_req)
    assert r_grade.status_code == 200
    grade_res = r_grade.json()
    assert grade_res["total_questions"] == 1
    assert grade_res["results"][0]["question_id"] == q1["id"]
    assert "explanation" in grade_res["results"][0]


def test_api_linux_lab():
    r_list = client.get("/api/v1/experiments/linux")
    assert r_list.status_code == 200
    exps = r_list.json()
    assert any(e["id"] == "cpu_info" for e in exps)

    r_run = client.post("/api/v1/experiments/linux/cpu_info/run", json={})
    assert r_run.status_code == 200
    run_data = r_run.json()
    assert run_data["exit_code"] == 0
    assert "Architecture:" in run_data["stdout"]


def test_api_topic_with_lesson_markdown():
    r = client.get("/api/v1/syllabus/cpu-scheduling")
    assert r.status_code == 200
    data = r.json()
    assert data["lesson_markdown"] is not None
    assert "# CPU Scheduling Algorithms" in data["lesson_markdown"]
