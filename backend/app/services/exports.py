"""JSON/CSV export of saved runs (FR-10)."""

from __future__ import annotations

import csv
import io
import json
from typing import Any


def to_json(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=2)


def to_csv(result: dict[str, Any]) -> str:
    """Tabular export. Per-entity rows when available, else flat metrics."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    metrics = result.get("metrics", {})
    rows = metrics.get("per_process")

    if rows:
        columns = list(rows[0].keys())
        writer.writerow(["run_id", "module", "algorithm", *columns])
        for row in rows:
            writer.writerow([result["run_id"], result["module"], result["algorithm"],
                             *[row.get(c, "") for c in columns]])
        averages = metrics.get("averages", {})
        if averages:
            writer.writerow([])
            writer.writerow(["run_id", "metric", "value"])
            for key, value in averages.items():
                writer.writerow([result["run_id"], f"average_{key}", value])
            for key in ("makespan", "cpu_utilization", "throughput", "context_switches", "idle_time"):
                if key in metrics:
                    writer.writerow([result["run_id"], key, metrics[key]])
    else:
        writer.writerow(["run_id", "metric", "value"])
        for key, value in metrics.items():
            if not isinstance(value, (list, dict)):
                writer.writerow([result["run_id"], key, value])
    return buf.getvalue()
