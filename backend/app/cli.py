"""OS Odyssey command-line interface (API spec §7).

Calls the same service layer as the HTTP API. Prints readable output by
default; ``--json`` emits the API-compatible schema.

Exit codes: 0 success, 2 invalid input / domain error, 1 unexpected error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .core.errors import InvalidInputError, OdysseyError
from .linux_lab import get_available_experiments, run_experiment
from .services import content, quizzes, runner
from .simulations import cpu, deadlock, disk, memory, synchronization

META_KEYS = {"description", "name", "module", "algorithms"}


def _load(path: str) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise InvalidInputError(f"Input file not found: {path}") from None
    except json.JSONDecodeError as exc:
        raise InvalidInputError(f"Input file is not valid JSON: {exc}") from None
    if not isinstance(data, dict):
        raise InvalidInputError("Input file must contain a JSON object.")
    return data


def _algo(name: str) -> str:
    return name.strip().lower().replace("-", "_")


def _emit_json(obj: Any) -> None:
    print(json.dumps(obj, indent=2))


# ---------------------------------------------------------------- formatting

def _table(headers: list[str], rows: list[list[Any]]) -> str:
    cells = [[str(h) for h in headers]] + [[str(c) for c in r] for r in rows]
    widths = [max(len(row[i]) for row in cells) for i in range(len(headers))]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    out = [line, "| " + " | ".join(h.ljust(w) for h, w in zip(cells[0], widths)) + " |", line]
    out += ["| " + " | ".join(c.rjust(w) for c, w in zip(r, widths)) + " |" for r in cells[1:]]
    out.append(line)
    return "\n".join(out)


def _gantt(segments: list[dict[str, Any]]) -> str:
    bar, axis = "|", str(segments[0]["start"]) if segments else ""
    for seg in segments:
        label = "idle" if seg["idle"] else seg["pid"]
        width = max(len(label) + 2, (seg["end"] - seg["start"]) * 2)
        bar += label.center(width) + "|"
        end = str(seg["end"])
        axis = axis.ljust(len(bar) - len(end)) + end
    return f"{bar}\n{axis}"


def _print_cpu(result: dict[str, Any]) -> None:
    m = result["metrics"]
    title = cpu.ALGORITHM_LABELS[result["algorithm"]]
    q = result["input_summary"].get("quantum")
    print(f"\nOS Odyssey · CPU Scheduling · {title}" + (f" (quantum={q})" if q else ""))
    print(f"run_id: {result['run_id']}\n")
    print("Gantt chart")
    print(_gantt(result["final_state"]["gantt"]))
    print()
    rows = [
        [
            r["pid"],
            r["arrival_time"],
            r["burst_time"],
            r["completion_time"],
            r["turnaround_time"],
            r["waiting_time"],
            r["response_time"],
        ]
        for r in m["per_process"]
    ]
    print(
        _table(
            ["PID", "Arrival", "Burst", "Completion", "Turnaround", "Waiting", "Response"], rows
        )
    )
    a = m["averages"]
    print(
        f"\nAverage turnaround: {a['turnaround_time']}   Average waiting: {a['waiting_time']}   "
        f"Average response: {a['response_time']}"
    )
    print(
        f"CPU utilization: {m['cpu_utilization'] * 100:.1f}%   Throughput: {m['throughput']} proc/unit   "
        f"Context switches: {m['context_switches']}"
    )
    for w in result["warnings"]:
        print(f"warning: {w}")


def _print_memory_allocation(result: dict[str, Any]) -> None:
    m = result["metrics"]
    title = memory.contiguous.ALLOCATION_LABELS.get(result["algorithm"], result["algorithm"])
    print(f"\nOS Odyssey · Contiguous Memory Allocation · {title}")
    print(f"run_id: {result['run_id']}\n")
    assign_rows = [
        [
            a["pid"],
            a["process_size"],
            "Allocated" if a["allocated"] else "Failed",
            a["block_id"] or "-",
            a["remaining_block_size"] if a["remaining_block_size"] is not None else "-",
        ]
        for a in result["final_state"]["assignments"]
    ]
    print(_table(["PID", "Size", "Status", "Block", "Remaining Block Size"], assign_rows))
    print(f"\nMemory utilization: {m['memory_utilization'] * 100:.1f}%")
    print(
        f"Processes allocated: {m['processes_allocated']}/{m['processes_requested']} ({m['allocation_success_rate']*100:.1f}%)"
    )
    print(f"Total free memory: {m['total_free']}   External fragmentation: {m['external_fragmentation']}")


def _print_page_replacement(result: dict[str, Any]) -> None:
    m = result["metrics"]
    title = memory.paging.PAGE_ALGORITHM_LABELS.get(result["algorithm"], result["algorithm"])
    print(f"\nOS Odyssey · Page Replacement · {title}")
    print(f"run_id: {result['run_id']}\n")
    step_rows = [
        [
            s["step"],
            s["page"],
            s["status"],
            s["victim"] or "-",
            "[" + ", ".join(s["frames"]) + "]",
        ]
        for s in result["final_state"]["steps"]
    ]
    print(_table(["Step", "Page Ref", "Result", "Victim", "Resident Frames"], step_rows))
    print(
        f"\nTotal references: {m['reference_count']}   Frames: {m['frame_count']}"
    )
    print(
        f"Page faults: {m['page_faults']} ({m['fault_rate']*100:.1f}%)   Page hits: {m['page_hits']} ({m['hit_rate']*100:.1f}%)"
    )


def _print_deadlock_safety(result: dict[str, Any]) -> None:
    m = result["metrics"]
    print(f"\nOS Odyssey · Deadlock Management · Banker's Safety Algorithm")
    print(f"run_id: {result['run_id']}\n")
    if m["is_safe"]:
        print(f"State: SAFE STATE")
        print(f"Safe sequence found: <{' -> '.join(m['safe_sequence'])}>\n")
    else:
        print(f"State: UNSAFE STATE")
        print(f"No safe sequence found. Unfinished processes: {m['unfinished_processes']}\n")

    trace_rows = [
        [
            t["step"],
            t["pid"],
            str(t["need"]),
            str(t["work_before"]),
            str(t["allocation"]),
            str(t["work_after"]),
        ]
        for t in result["final_state"]["step_trace"]
    ]
    if trace_rows:
        print(_table(["Step", "PID", "Need", "Work (Before)", "Allocation Released", "Work (After)"], trace_rows))


def _print_deadlock_detection(result: dict[str, Any]) -> None:
    m = result["metrics"]
    print(f"\nOS Odyssey · Deadlock Management · Deadlock Detection")
    print(f"run_id: {result['run_id']}\n")
    if m["is_deadlocked"]:
        print(f"Status: DEADLOCK DETECTED")
        print(f"Deadlocked processes: {m['deadlocked_processes']}\n")
    else:
        print(f"Status: NO DEADLOCK DETECTED")
        print("All processes can finish.\n")

    trace_rows = [
        [
            t["step"],
            t["pid"],
            str(t["request"]),
            str(t["work_before"]),
            str(t["allocation"]),
            str(t["work_after"]),
        ]
        for t in result["final_state"]["step_trace"]
    ]
    if trace_rows:
        print(_table(["Step", "PID", "Request", "Work (Before)", "Allocation Released", "Work (After)"], trace_rows))


def _print_compare(result: dict[str, Any]) -> None:
    print(f"\nOS Odyssey · Compare · {result['module']}")
    print(f"comparison_id: {result['comparison_id']}\n")
    metric_defs = result["metrics"]
    headers = ["Algorithm"] + [m["label"] for m in metric_defs]
    rows = [[row["label"]] + [row[m["key"]] for m in metric_defs] for row in result["table"]]
    print(_table(headers, rows))
    print("\nObservations")
    for note in result["observations"]:
        print(f"  - {note}")


def _print_disk(result: dict[str, Any]) -> None:
    m = result["metrics"]
    algo = result["algorithm"]
    title = disk.scheduler.DISK_ALGORITHM_LABELS.get(algo, algo)
    print(f"\nOS Odyssey · Disk Scheduling · {title}")
    print(f"run_id: {result['run_id']}\n")
    print(f"Total Head Movement: {m['total_head_movement']} tracks")
    print(f"Average Seek Distance: {m['average_seek_distance']} tracks/request")
    print(f"Direction Changes: {m['direction_changes']}   Wraparounds: {m['wraparounds']}")
    print(f"Service Order: {' -> '.join(str(t) for t in m['service_order'])}\n")


def _print_sync(result: dict[str, Any]) -> None:
    m = result["metrics"]
    scen = result["algorithm"]
    print(f"\nOS Odyssey · Synchronization Laboratory · {scen}")
    print(f"run_id: {result['run_id']}\n")
    print(f"Total Micro-steps: {m['total_steps']}   Context Switches: {m['context_switches']}")
    print(f"Expected Value: {m['expected_value']}   Actual Value: {m['actual_value']}")
    print(f"Lost Updates: {m['lost_updates']}   Race Condition: {'YES' if m['race_condition_occurred'] else 'NO'}")
    if m.get("deadlock_detected"):
        print("WARNING: Deadlock detected! Threads blocked on unreleased synchronization primitives.\n")


def _print_linux(result: dict[str, Any]) -> None:
    print(f"\nOS Odyssey · Linux Experimentation · {result['experiment_id']}")
    print(f"Command Mimicked: {result['command_name']} {' '.join(result['args'])}")
    print(f"Execution Time: {result['execution_time_ms']} ms   Exit Code: {result['exit_code']}\n")
    print(result["stdout"])


# ---------------------------------------------------------------- commands

def cmd_health(args: argparse.Namespace) -> int:
    overview = content.syllabus_overview()
    info = {
        "status": "ok",
        "version": __version__,
        "modules": {lab["id"]: lab["status"] for lab in overview["labs"]},
    }
    if args.json:
        _emit_json(info)
    else:
        print(f"OS Odyssey {__version__} — engine OK")
        for k, v in info["modules"].items():
            print(f"  {k:<20} {v}")
    return 0


def cmd_syllabus(args: argparse.Namespace) -> int:
    overview = content.syllabus_overview()
    units = [u for u in overview["units"] if args.unit in (None, u["number"])]
    if args.json:
        _emit_json({**overview, "units": units})
        return 0
    for u in units:
        c = u["coverage"]
        print(
            f"\nUNIT {u['number']:02d} · {u['title']}  ({c['topics']} topics, {c['interactive_lab']} lab-backed)"
        )
        for t in u["topics"]:
            tag = "LAB   " if t["coverage"] == "interactive_lab" else "GUIDED"
            status = f" [{t['lab_status']}]" if t["lab_status"] else ""
            print(f"  {tag}  {t['id']:<28} {t['title']}{status}")
    return 0


def cmd_cpu(args: argparse.Namespace) -> int:
    data = _load(args.input)
    payload = {k: v for k, v in data.items() if k not in META_KEYS}
    if args.algorithm:
        payload["algorithm"] = _algo(args.algorithm)
    if args.quantum is not None:
        payload["quantum"] = args.quantum
    if "algorithm" not in payload:
        raise InvalidInputError(
            "No algorithm given: pass --algorithm or include 'algorithm' in the input file."
        )
    result = runner.run_cpu(payload, source="cli")
    _emit_json(result) if args.json else _print_cpu(result)
    return 0


def cmd_page(args: argparse.Namespace) -> int:
    data = _load(args.input)
    payload = {k: v for k, v in data.items() if k not in META_KEYS}
    if args.algorithm:
        payload["algorithm"] = _algo(args.algorithm)
    if args.frames is not None:
        payload["frame_count"] = args.frames
    if "algorithm" not in payload:
        raise InvalidInputError("Pass --algorithm or include 'algorithm' in input file.")
    result = runner.run_page_replacement(payload, source="cli")
    _emit_json(result) if args.json else _print_page_replacement(result)
    return 0


def cmd_memory_alloc(args: argparse.Namespace) -> int:
    data = _load(args.input)
    payload = {k: v for k, v in data.items() if k not in META_KEYS}
    if args.algorithm:
        payload["algorithm"] = _algo(args.algorithm)
    if "algorithm" not in payload:
        raise InvalidInputError("Pass --algorithm or include 'algorithm' in input file.")
    result = runner.run_memory_allocation(payload, source="cli")
    _emit_json(result) if args.json else _print_memory_allocation(result)
    return 0


def cmd_deadlock_check(args: argparse.Namespace) -> int:
    data = _load(args.input)
    payload = {k: v for k, v in data.items() if k not in META_KEYS | {"algorithm"}}
    if "maximum" in payload:
        result = runner.run_deadlock_safety(payload, source="cli")
        _emit_json(result) if args.json else _print_deadlock_safety(result)
    elif "request" in payload:
        result = runner.run_deadlock_detection(payload, source="cli")
        _emit_json(result) if args.json else _print_deadlock_detection(result)
    else:
        raise InvalidInputError("Input must include 'maximum' (Banker's) or 'request' (Detection) matrix.")
    return 0


def cmd_disk(args: argparse.Namespace) -> int:
    data = _load(args.input)
    payload = {k: v for k, v in data.items() if k not in META_KEYS}
    if args.algorithm:
        payload["algorithm"] = _algo(args.algorithm)
    if args.head is not None:
        payload["head"] = args.head
    if args.direction:
        payload["direction"] = args.direction
    if "algorithm" not in payload:
        raise InvalidInputError("Pass --algorithm or include 'algorithm' in input file.")
    result = runner.run_disk(payload, source="cli")
    _emit_json(result) if args.json else _print_disk(result)
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    data = _load(args.input) if args.input else {}
    payload = {k: v for k, v in data.items() if k not in META_KEYS}
    if args.scenario:
        payload["scenario"] = _algo(args.scenario)
    if args.threads is not None:
        payload["threads"] = args.threads
    if args.iterations is not None:
        payload["iterations"] = args.iterations
    if "scenario" not in payload:
        payload["scenario"] = "race_condition"
    result = runner.run_synchronization(payload, source="cli")
    _emit_json(result) if args.json else _print_sync(result)
    return 0


def cmd_linux_probe(args: argparse.Namespace) -> int:
    params = _load(args.params) if args.params else {}
    result = run_experiment(args.experiment, params)
    if args.json:
        _emit_json(result.model_dump())
    else:
        _print_linux(result.model_dump())
    return 0


def cmd_quiz(args: argparse.Namespace) -> int:
    qs = quizzes.get_quiz_questions(unit=args.unit, limit=args.limit or 20)
    if args.json:
        _emit_json([q.model_dump() for q in qs])
    else:
        print(f"\nOS Odyssey · Quiz Bank (Unit {args.unit or 'All'}) — {len(qs)} Questions\n")
        for i, q in enumerate(qs, 1):
            print(f"[{i}] ({q.id}) [{q.difficulty.upper()}] {q.prompt}")
            if q.options:
                for opt in q.options:
                    print(f"    - {opt}")
            else:
                print("    [Numerical answer required]")
            print()
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    data = _load(args.input)
    module = args.module or data.get("module") or "cpu_scheduling"
    if "workload" in data:
        workload = data["workload"]
    else:
        workload = {k: v for k, v in data.items() if k not in META_KEYS | {"algorithm"}}
    if args.algorithms:
        algorithms = [_algo(a) for a in args.algorithms.split(",") if a.strip()]
    elif data.get("algorithms"):
        algorithms = [_algo(a) for a in data["algorithms"]]
    else:
        algorithms = _default_algorithms(module, workload)
    result = runner.compare(
        {"module": module, "algorithms": algorithms, "workload": workload}, source="cli"
    )
    if args.json:
        _emit_json(result)
    else:
        _print_compare(result)
    return 0


def _default_algorithms(module: str, workload: dict[str, Any]) -> list[str]:
    if module == "cpu_scheduling":
        procs = workload.get("processes") or []
        has_priority = bool(procs) and all(
            isinstance(p, dict) and p.get("priority") is not None for p in procs
        )
        algos = [a for a in cpu.ALGORITHMS if has_priority or a not in cpu.NEEDS_PRIORITY]
        if workload.get("quantum") is None:
            algos = [a for a in algos if a not in cpu.NEEDS_QUANTUM]
        return algos
    elif module == "memory_allocation":
        return list(memory.ALLOCATION_ALGORITHMS)
    elif module == "page_replacement":
        return list(memory.PAGE_ALGORITHMS)
    elif module == "disk_scheduling":
        return list(disk.scheduler.DISK_ALGORITHMS)
    return []


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="os-odyssey", description="OS Odyssey simulation engine CLI"
    )
    parser.add_argument("--version", action="version", version=f"os-odyssey {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str, func, help_: str) -> argparse.ArgumentParser:
        p = sub.add_parser(name, help=help_)
        p.add_argument("--json", action="store_true", help="emit API-compatible JSON")
        p.set_defaults(func=func)
        return p

    add("health", cmd_health, "check the engine and list module status")

    p = add("syllabus", cmd_syllabus, "list syllabus units and topics")
    p.add_argument("--unit", type=int, choices=[1, 2, 3, 4])

    p = add("cpu-schedule", cmd_cpu, "run a CPU scheduling simulation")
    p.add_argument("--input", required=True, help="workload JSON file")
    p.add_argument(
        "--algorithm", help="fcfs | sjf | srtf | round-robin | priority | priority-preemptive"
    )
    p.add_argument("--quantum", type=int, help="time quantum for round-robin")

    p = add("memory-alloc", cmd_memory_alloc, "run contiguous memory allocation simulation")
    p.add_argument("--input", required=True, help="allocation workload JSON file")
    p.add_argument("--algorithm", help="first-fit | best-fit | worst-fit")

    p = add("page-replacement", cmd_page, "run page replacement simulation")
    p.add_argument("--input", required=True, help="paging workload JSON file")
    p.add_argument("--algorithm", help="fifo | lru | optimal")
    p.add_argument("--frames", type=int, help="number of frames")

    p = add("deadlock-check", cmd_deadlock_check, "run Banker's Algorithm or Deadlock Detection")
    p.add_argument("--input", required=True, help="deadlock matrices JSON file")

    p = add("disk-schedule", cmd_disk, "run disk head scheduling simulation")
    p.add_argument("--input", required=True, help="disk workload JSON file")
    p.add_argument("--algorithm", help="fcfs | sstf | scan | c_scan | look | c_look")
    p.add_argument("--head", type=int, help="initial cylinder / track")
    p.add_argument("--direction", choices=["up", "down"], help="sweep direction")

    p = add("sync-run", cmd_sync, "run controlled thread interleaving synchronization simulation")
    p.add_argument("--input", help="optional synchronization config JSON file")
    p.add_argument("--scenario", choices=["race_condition", "mutex_counter", "bounded_buffer"])
    p.add_argument("--threads", type=int, help="number of concurrent threads")
    p.add_argument("--iterations", type=int, help="iterations per thread")

    p = add("linux-probe", cmd_linux_probe, "run an allowlisted bounded Linux experiment")
    p.add_argument("--experiment", required=True, choices=["process_tree", "memory_stats", "cpu_info", "file_descriptors", "disk_usage"])
    p.add_argument("--params", help="optional parameters JSON file")

    p = add("quiz", cmd_quiz, "retrieve practice questions from question bank")
    p.add_argument("--unit", type=int, choices=[1, 2, 3, 4], help="filter by syllabus unit")
    p.add_argument("--limit", type=int, help="max questions to return")

    p = add("compare", cmd_compare, "compare algorithms on the same workload")
    p.add_argument("--input", required=True, help="workload JSON file")
    p.add_argument(
        "--module", choices=["cpu_scheduling", "memory_allocation", "page_replacement", "disk_scheduling"]
    )
    p.add_argument("--algorithms", help="comma-separated list (default: all applicable)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except OdysseyError as exc:
        if getattr(args, "json", False):
            _emit_json(exc.to_dict())
        else:
            print(f"error [{exc.code}]: {exc.message}", file=sys.stderr)
            for d in exc.details[1:6]:
                print(f"  - {d['field']}: {d['issue']}", file=sys.stderr)
        return 2
    except Exception as exc:  # pragma: no cover - safety net
        print(f"error [INTERNAL_ERROR]: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
