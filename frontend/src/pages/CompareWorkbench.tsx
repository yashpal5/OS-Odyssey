import React, { useState } from "react";
import { api, ApiError } from "../lib/api";
import { fmt, humanAlgorithm } from "../lib/format";
import type { CompareResult } from "../lib/types";

const MODULE_OPTIONS = [
  { id: "cpu_scheduling", label: "CPU Scheduling" },
  { id: "memory_allocation", label: "Contiguous Memory Allocation" },
  { id: "page_replacement", label: "Page Replacement" },
  { id: "disk_scheduling", label: "Disk Scheduling" },
];

const MODULE_ALGORITHMS: Record<string, string[]> = {
  cpu_scheduling: [
    "fcfs",
    "sjf",
    "srtf",
    "round_robin",
    "priority",
    "priority_preemptive",
  ],
  memory_allocation: ["first_fit", "best_fit", "worst_fit"],
  page_replacement: ["fifo", "lru", "optimal"],
  disk_scheduling: ["fcfs", "sstf", "scan", "c_scan", "look", "c_look"],
};

const DEFAULT_WORKLOADS: Record<string, Record<string, unknown>> = {
  cpu_scheduling: {
    quantum: 2,
    priority_order: "lower_first",
    processes: [
      { pid: "P1", arrival_time: 0, burst_time: 8, priority: 3 },
      { pid: "P2", arrival_time: 1, burst_time: 4, priority: 1 },
      { pid: "P3", arrival_time: 2, burst_time: 9, priority: 4 },
      { pid: "P4", arrival_time: 3, burst_time: 5, priority: 2 },
    ],
  },
  memory_allocation: {
    blocks: [
      { block_id: "B1", size: 100 },
      { block_id: "B2", size: 500 },
      { block_id: "B3", size: 200 },
      { block_id: "B4", size: 300 },
      { block_id: "B5", size: 600 },
    ],
    processes: [
      { pid: "P1", size: 212 },
      { pid: "P2", size: 417 },
      { pid: "P3", size: 112 },
      { pid: "P4", size: 426 },
    ],
  },
  page_replacement: {
    frame_count: 3,
    reference_string: [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1],
  },
  disk_scheduling: {
    head: 53,
    requests: [98, 183, 37, 122, 14, 124, 65, 67],
    disk_min: 0,
    disk_max: 199,
    direction: "up",
    count_wraparound: true,
  },
};

export const CompareWorkbench: React.FC = () => {
  const [selectedModule, setSelectedModule] = useState<string>("cpu_scheduling");
  const [selectedAlgos, setSelectedAlgos] = useState<string[]>(
    MODULE_ALGORITHMS.cpu_scheduling.slice(0, 4)
  );
  const [result, setResult] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  const handleModuleChange = (mod: string) => {
    setSelectedModule(mod);
    setSelectedAlgos(MODULE_ALGORITHMS[mod] ?? []);
    setResult(null);
    setError(null);
  };

  const toggleAlgo = (algo: string) => {
    if (selectedAlgos.includes(algo)) {
      if (selectedAlgos.length <= 1) return;
      setSelectedAlgos(selectedAlgos.filter((a) => a !== algo));
    } else {
      setSelectedAlgos([...selectedAlgos, algo]);
    }
  };

  const runComparison = async () => {
    setLoading(true);
    setError(null);
    try {
      const workload = DEFAULT_WORKLOADS[selectedModule];
      const res = await api.compare(selectedModule, selectedAlgos, workload);
      setResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setLoading(false);
    }
  };

  const availableAlgos = MODULE_ALGORITHMS[selectedModule] ?? [];

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "6px" }}>
        <div className="eyebrow">
          ANALYSIS & METRICS <span className="accent">·</span> COMMON WORKLOAD BENCHMARK
        </div>
        <h1 className="page-title">Algorithm Comparison Workbench</h1>
        <p className="lede">
          Evaluate multiple operating system algorithms against the exact same deterministic workload
          to directly observe comparative trade-offs in scheduling, contiguous allocation, and page faults.
        </p>

        {/* Module Selector Pills */}
        <div className="row" style={{ marginTop: "12px", gap: "8px" }}>
          {MODULE_OPTIONS.map((m) => (
            <button
              key={m.id}
              className={`btn btn-sm ${selectedModule === m.id ? "btn-primary" : ""}`}
              onClick={() => handleModuleChange(m.id)}
            >
              {m.label}
            </button>
          ))}
        </div>
      </header>

      {/* Control panel */}
      <div className="panel stack" style={{ gap: "16px" }}>
        <div className="panel-head">
          <div>
            <h2 className="panel-title">Select Algorithms to Benchmark</h2>
            <div className="panel-sub">
              Executing against common standard benchmark dataset for {selectedModule.replace("_", " ")}
            </div>
          </div>
          <button
            className="btn btn-accent"
            onClick={runComparison}
            disabled={loading || selectedAlgos.length === 0}
          >
            {loading ? "Comparing..." : "▶ Run Comparison"}
          </button>
        </div>

        <div className="row" style={{ gap: "8px" }}>
          {availableAlgos.map((algo) => {
            const isSelected = selectedAlgos.includes(algo);
            return (
              <button
                key={algo}
                className={`btn btn-sm ${isSelected ? "btn-primary" : "btn-ghost"}`}
                style={{
                  border: isSelected ? "1px solid var(--ink)" : "1px solid var(--line)",
                  background: isSelected ? "var(--ink)" : "var(--paper-2)",
                }}
                onClick={() => toggleAlgo(algo)}
              >
                {isSelected ? "✓ " : "+ "} {humanAlgorithm(algo)}
              </button>
            );
          })}
        </div>

        {/* Workload summary pill */}
        <div
          className="row small muted"
          style={{
            gap: "14px",
            background: "var(--paper-2)",
            padding: "10px 14px",
            borderRadius: "8px",
          }}
        >
          {selectedModule === "cpu_scheduling" && (
            <>
              <span><strong>Workload:</strong> 4 Processes (Burst: 8, 4, 9, 5)</span>
              <span><strong>Quantum:</strong> 2</span>
              <span><strong>Priority:</strong> lower_first</span>
            </>
          )}
          {selectedModule === "memory_allocation" && (
            <>
              <span><strong>Blocks:</strong> 5 holes (100, 500, 200, 300, 600 KB)</span>
              <span><strong>Requests:</strong> 4 processes (212, 417, 112, 426 KB)</span>
            </>
          )}
          {selectedModule === "page_replacement" && (
            <>
              <span><strong>Frames:</strong> 3 Frame slots</span>
              <span><strong>Reference String:</strong> 20 textbook page references</span>
            </>
          )}
          <span style={{ marginLeft: "auto" }}>Deterministic Common Input</span>
        </div>
      </div>

      {error && (
        <div className="alert alert-err">
          <div>
            <strong>Comparison Failed:</strong> {error.message}
          </div>
        </div>
      )}

      {!result && !error && (
        <div className="panel empty">
          <h3>Ready for Benchmark</h3>
          <p className="small muted">
            Select algorithms above and click <strong>Run Comparison</strong> to generate the evaluation matrix.
          </p>
        </div>
      )}

      {result && (
        <div className="stack" style={{ gap: "20px" }}>
          {/* Comparison Table */}
          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Comparative Performance Table</h2>
              <span className="chip chip-ok chip-dot">Computed metrics</span>
            </div>

            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr>
                    <th>Algorithm</th>
                    {result.metrics.map((m) => (
                      <th key={m.key} className="num">
                        {m.label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {result.table.map((row) => (
                    <tr key={row.algorithm}>
                      <td>
                        <strong>{row.label}</strong>
                      </td>
                      {result.metrics.map((m) => {
                        const val = row[m.key];
                        return (
                          <td key={m.key} className="num">
                            {typeof val === "number" ? fmt(val) : String(val)}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Computed Observations */}
          <div className="panel">
            <h2 className="panel-title" style={{ marginBottom: "12px" }}>
              Algorithmic Trade-Off Observations
            </h2>
            <ul
              style={{
                margin: 0,
                paddingLeft: "20px",
                display: "flex",
                flexDirection: "column",
                gap: "8px",
              }}
            >
              {result.observations.map((obs, idx) => (
                <li key={idx} className="small">
                  {obs}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};
