import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import { colorFor, fmt, pct } from "../lib/format";
import type { CpuAlgorithm, CpuResult, PriorityOrder, ProcessSpec } from "../lib/types";

const PRESETS: Record<string, { label: string; quantum: number; priorityOrder: PriorityOrder; processes: ProcessSpec[] }> = {
  basic: {
    label: "3 Staggered Processes (API Spec 4.1)",
    quantum: 2,
    priorityOrder: "lower_first",
    processes: [
      { pid: "P1", arrival_time: 0, burst_time: 5, priority: 2 },
      { pid: "P2", arrival_time: 1, burst_time: 3, priority: 1 },
      { pid: "P3", arrival_time: 2, burst_time: 1, priority: 3 },
    ],
  },
  textbook: {
    label: "Classic Preemption (SRTF vs SJF)",
    quantum: 3,
    priorityOrder: "lower_first",
    processes: [
      { pid: "P1", arrival_time: 0, burst_time: 8, priority: 3 },
      { pid: "P2", arrival_time: 1, burst_time: 4, priority: 1 },
      { pid: "P3", arrival_time: 2, burst_time: 9, priority: 4 },
      { pid: "P4", arrival_time: 3, burst_time: 5, priority: 2 },
    ],
  },
  priority: {
    label: "Priority Benchmark (Silberschatz)",
    quantum: 2,
    priorityOrder: "lower_first",
    processes: [
      { pid: "P1", arrival_time: 0, burst_time: 10, priority: 3 },
      { pid: "P2", arrival_time: 0, burst_time: 1, priority: 1 },
      { pid: "P3", arrival_time: 0, burst_time: 2, priority: 4 },
      { pid: "P4", arrival_time: 0, burst_time: 1, priority: 5 },
      { pid: "P5", arrival_time: 0, burst_time: 5, priority: 2 },
    ],
  },
  idle: {
    label: "Idle Gap Schedule",
    quantum: 2,
    priorityOrder: "lower_first",
    processes: [
      { pid: "P1", arrival_time: 0, burst_time: 2, priority: 1 },
      { pid: "P2", arrival_time: 5, burst_time: 1, priority: 2 },
      { pid: "P3", arrival_time: 6, burst_time: 3, priority: 3 },
    ],
  },
};

export const CpuSchedulingLab: React.FC = () => {
  const [algorithm, setAlgorithm] = useState<CpuAlgorithm>("round_robin");
  const [quantum, setQuantum] = useState<number>(2);
  const [priorityOrder, setPriorityOrder] = useState<PriorityOrder>("lower_first");
  const [processes, setProcesses] = useState<ProcessSpec[]>(PRESETS.basic.processes);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<CpuResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  const [selectedEventSeq, setSelectedEventSeq] = useState<number | null>(null);

  const loadPreset = (key: string) => {
    const p = PRESETS[key];
    if (!p) return;
    setProcesses(p.processes);
    setQuantum(p.quantum);
    setPriorityOrder(p.priorityOrder);
  };

  const handleProcessChange = (index: number, field: keyof ProcessSpec, val: string) => {
    const updated = [...processes];
    if (field === "pid") {
      updated[index] = { ...updated[index], pid: val };
    } else {
      const num = parseInt(val, 10);
      updated[index] = { ...updated[index], [field]: isNaN(num) ? 0 : num };
    }
    setProcesses(updated);
  };

  const addProcess = () => {
    const nextNum = processes.length + 1;
    setProcesses([...processes, { pid: `P${nextNum}`, arrival_time: 0, burst_time: 4, priority: 1 }]);
  };

  const removeProcess = (idx: number) => {
    if (processes.length <= 1) return;
    setProcesses(processes.filter((_, i) => i !== idx));
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runCpu({
        algorithm,
        processes,
        quantum: algorithm === "round_robin" ? quantum : undefined,
        priority_order: priorityOrder,
      });
      setResult(res);
      setSelectedEventSeq(null);
    } catch (e) {
      if (e instanceof ApiError) {
        setError(e);
      } else {
        setError(new ApiError(0, "UNKNOWN", String(e)));
      }
    } finally {
      setRunning(false);
    }
  };

  const pids = processes.map((p) => p.pid);

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "6px" }}>
        <div className="row">
          <Link to="/syllabus" className="small muted">
            ← Syllabus
          </Link>
          <span className="muted small">/</span>
          <span className="small muted">Unit 1</span>
        </div>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">LAB 01 · CPU SCHEDULING</div>
            <h1 className="page-title">CPU Scheduling Laboratory</h1>
          </div>
          <div className="row">
            <Link to="/compare" className="btn btn-sm">
              Open in Comparison Workbench →
            </Link>
          </div>
        </div>
        <p className="lede">
          Configure process arrival sequences, burst requirements, and priorities. Execute and inspect discrete
          scheduling events, full Gantt timeline transitions, and derived waiting/turnaround metrics.
        </p>
      </header>

      {/* Main Workbench Layout: 2 Columns */}
      <div className="grid grid-2" style={{ gridTemplateColumns: "380px 1fr", alignItems: "start" }}>
        {/* Left Column: Configuration & Controls */}
        <div className="stack" style={{ gap: "18px" }}>
          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Workload Preset</h2>
            </div>
            <div className="field">
              <label htmlFor="preset-select">Load sample case:</label>
              <select
                id="preset-select"
                className="select"
                onChange={(e) => loadPreset(e.target.value)}
                defaultValue="basic"
              >
                {Object.entries(PRESETS).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Algorithm Configuration</h2>
            </div>

            <div className="stack" style={{ gap: "14px" }}>
              <div className="field">
                <label htmlFor="algo-select">Scheduling Policy:</label>
                <select
                  id="algo-select"
                  className="select"
                  value={algorithm}
                  onChange={(e) => setAlgorithm(e.target.value as CpuAlgorithm)}
                >
                  <option value="fcfs">First-Come, First-Served (FCFS)</option>
                  <option value="sjf">Shortest Job First (non-preemptive)</option>
                  <option value="srtf">Shortest Remaining Time First (SRTF)</option>
                  <option value="round_robin">Round Robin (RR)</option>
                  <option value="priority">Priority (non-preemptive)</option>
                  <option value="priority_preemptive">Priority (preemptive)</option>
                </select>
              </div>

              {algorithm === "round_robin" && (
                <div className="field">
                  <label htmlFor="quantum-input">Time Quantum (q):</label>
                  <input
                    id="quantum-input"
                    type="number"
                    min={1}
                    max={100}
                    className="input"
                    value={quantum}
                    onChange={(e) => setQuantum(parseInt(e.target.value, 10) || 1)}
                  />
                </div>
              )}

              {(algorithm === "priority" || algorithm === "priority_preemptive") && (
                <div className="field">
                  <label htmlFor="prio-order">Priority Direction:</label>
                  <select
                    id="prio-order"
                    className="select"
                    value={priorityOrder}
                    onChange={(e) => setPriorityOrder(e.target.value as PriorityOrder)}
                  >
                    <option value="lower_first">Lower number = Higher Priority (Unix/Standard)</option>
                    <option value="higher_first">Higher number = Higher Priority</option>
                  </select>
                </div>
              )}
            </div>
          </div>

          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Process Workload Table</h2>
              <button className="btn btn-sm btn-ghost" onClick={addProcess}>
                + Add Process
              </button>
            </div>

            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr>
                    <th>PID</th>
                    <th>Arrival</th>
                    <th>Burst</th>
                    <th>Prio</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {processes.map((p, idx) => (
                    <tr key={idx}>
                      <td>
                        <input
                          type="text"
                          className="input"
                          style={{ width: "55px", padding: "4px 6px" }}
                          value={p.pid}
                          onChange={(e) => handleProcessChange(idx, "pid", e.target.value)}
                        />
                      </td>
                      <td>
                        <input
                          type="number"
                          min={0}
                          className="input"
                          style={{ width: "55px", padding: "4px 6px" }}
                          value={p.arrival_time}
                          onChange={(e) => handleProcessChange(idx, "arrival_time", e.target.value)}
                        />
                      </td>
                      <td>
                        <input
                          type="number"
                          min={1}
                          className="input"
                          style={{ width: "55px", padding: "4px 6px" }}
                          value={p.burst_time}
                          onChange={(e) => handleProcessChange(idx, "burst_time", e.target.value)}
                        />
                      </td>
                      <td>
                        <input
                          type="number"
                          min={0}
                          className="input"
                          style={{ width: "50px", padding: "4px 6px" }}
                          value={p.priority ?? 0}
                          onChange={(e) => handleProcessChange(idx, "priority", e.target.value)}
                        />
                      </td>
                      <td>
                        <button
                          className="btn btn-sm btn-ghost"
                          style={{ color: "var(--red)", padding: "2px 6px" }}
                          onClick={() => removeProcess(idx)}
                          disabled={processes.length <= 1}
                          title="Remove process"
                        >
                          ✕
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div style={{ marginTop: "16px" }}>
              <button
                className="btn btn-accent"
                style={{ width: "100%", padding: "11px" }}
                onClick={runSimulation}
                disabled={running}
              >
                {running ? "Simulating..." : "▶ Run Simulation"}
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Visual Workbench & Results */}
        <div className="stack" style={{ gap: "20px" }}>
          {error && (
            <div className="alert alert-err">
              <div>
                <strong>Simulation Error [{error.code}]:</strong> {error.message}
                {error.details.length > 0 && (
                  <ul style={{ margin: "4px 0 0 0", paddingLeft: "18px" }}>
                    {error.details.map((d, i) => (
                      <li key={i}>
                        <code>{d.field}</code>: {d.issue}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          )}

          {!result && !error && (
            <div className="panel empty">
              <h3>Simulation Workbench Ready</h3>
              <p className="small muted">
                Click <strong>Run Simulation</strong> to compute the schedule, render the execution Gantt chart,
                and trace discrete process state transitions.
              </p>
            </div>
          )}

          {result && (
            <>
              {/* Summary Metrics Strip */}
              <div className="grid grid-3">
                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Average Waiting Time</div>
                  <div style={{ fontSize: "28px", fontWeight: "800", color: "var(--orange-ink)" }}>
                    {fmt(result.metrics.averages.waiting_time)} <span className="small muted">time units</span>
                  </div>
                </div>

                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Avg Turnaround Time</div>
                  <div style={{ fontSize: "28px", fontWeight: "800" }}>
                    {fmt(result.metrics.averages.turnaround_time)} <span className="small muted">time units</span>
                  </div>
                </div>

                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">CPU Utilization</div>
                  <div style={{ fontSize: "28px", fontWeight: "800", color: "var(--green)" }}>
                    {pct(result.metrics.cpu_utilization)}
                  </div>
                  <div className="muted small">Throughput: {result.metrics.throughput} proc/unit</div>
                </div>
              </div>

              {/* Gantt Chart Panel */}
              <div className="panel">
                <div className="panel-head">
                  <div>
                    <h2 className="panel-title">Execution Gantt Chart</h2>
                    <div className="panel-sub">
                      Makespan: {result.metrics.start_time} → {result.metrics.end_time} ({result.metrics.makespan} time units)
                    </div>
                  </div>
                  <div className="row">
                    <a
                      href={api.exportUrl(result.run_id, "json")}
                      download
                      className="btn btn-sm btn-ghost"
                    >
                      Export JSON
                    </a>
                    <a
                      href={api.exportUrl(result.run_id, "csv")}
                      download
                      className="btn btn-sm btn-ghost"
                    >
                      Export CSV
                    </a>
                  </div>
                </div>

                {/* Visual Gantt Bar */}
                <div style={{ margin: "20px 0" }}>
                  <div
                    style={{
                      display: "flex",
                      height: "46px",
                      borderRadius: "8px",
                      overflow: "hidden",
                      border: "1px solid var(--line)",
                      background: "#e8e5dc",
                    }}
                  >
                    {result.final_state.gantt.map((seg, idx) => {
                      const duration = seg.end - seg.start;
                      const flexGrow = duration;
                      const bg = seg.idle ? "#e2ded5" : colorFor(seg.pid || "", pids);
                      const isHovered = selectedEventSeq !== null && result.events.find(e => e.seq === selectedEventSeq)?.time === seg.start;

                      return (
                        <div
                          key={idx}
                          style={{
                            flex: `${flexGrow} 0 0%`,
                            background: bg,
                            color: seg.idle ? "var(--muted)" : "#ffffff",
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            justifyContent: "center",
                            borderRight: "1px solid rgba(255,255,255,0.4)",
                            fontWeight: 700,
                            fontSize: "13px",
                            outline: isHovered ? "3px solid var(--ink)" : "none",
                            outlineOffset: "-2px",
                          }}
                          title={seg.idle ? `CPU Idle (${seg.start}..${seg.end})` : `${seg.pid} (${seg.start}..${seg.end})`}
                        >
                          <span>{seg.idle ? "idle" : seg.pid}</span>
                          <span style={{ fontSize: "10px", opacity: 0.85 }}>{duration}u</span>
                        </div>
                      );
                    })}
                  </div>

                  {/* Axis Markers */}
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      fontSize: "11px",
                      fontFamily: "var(--mono)",
                      color: "var(--muted)",
                      marginTop: "6px",
                      padding: "0 2px",
                    }}
                  >
                    {result.final_state.gantt.map((seg, idx) => (
                      <span key={idx} style={{ minWidth: "16px" }}>
                        {seg.start}
                      </span>
                    ))}
                    <span>{result.final_state.end_time}</span>
                  </div>
                </div>

                {/* Process Metrics Table */}
                <div className="table-wrap" style={{ marginTop: "16px" }}>
                  <table className="data">
                    <thead>
                      <tr>
                        <th>Process</th>
                        <th className="num">Arrival</th>
                        <th className="num">Burst</th>
                        <th className="num">First Run</th>
                        <th className="num">Completion</th>
                        <th className="num">Turnaround</th>
                        <th className="num">Waiting</th>
                        <th className="num">Response</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.metrics.per_process.map((row) => (
                        <tr key={row.pid}>
                          <td>
                            <span
                              className="swatch"
                              style={{ background: colorFor(row.pid, pids) }}
                            />
                            <strong>{row.pid}</strong>
                          </td>
                          <td className="num">{row.arrival_time}</td>
                          <td className="num">{row.burst_time}</td>
                          <td className="num">{row.first_start}</td>
                          <td className="num">{row.completion_time}</td>
                          <td className="num">{row.turnaround_time}</td>
                          <td className="num" style={{ fontWeight: 700 }}>
                            {row.waiting_time}
                          </td>
                          <td className="num">{row.response_time}</td>
                        </tr>
                      ))}
                    </tbody>
                    <tfoot>
                      <tr>
                        <td>Averages</td>
                        <td colSpan={4}></td>
                        <td className="num">{fmt(result.metrics.averages.turnaround_time)}</td>
                        <td className="num">{fmt(result.metrics.averages.waiting_time)}</td>
                        <td className="num">{fmt(result.metrics.averages.response_time)}</td>
                      </tr>
                    </tfoot>
                  </table>
                </div>
              </div>

              {/* Event Trace Timeline */}
              <div className="panel">
                <div className="panel-head">
                  <div>
                    <h2 className="panel-title">Discrete Event Execution Trace</h2>
                    <div className="panel-sub">
                      Monotonically recorded execution events driving state transitions
                    </div>
                  </div>
                  <span className="chip">{result.events.length} events</span>
                </div>

                <div
                  style={{
                    maxHeight: "280px",
                    overflowY: "auto",
                    display: "flex",
                    flexDirection: "column",
                    gap: "6px",
                  }}
                >
                  {result.events.map((e) => {
                    const isSelected = selectedEventSeq === e.seq;
                    return (
                      <div
                        key={e.seq}
                        onClick={() => setSelectedEventSeq(isSelected ? null : e.seq)}
                        style={{
                          display: "flex",
                          alignItems: "center",
                          gap: "10px",
                          padding: "8px 12px",
                          borderRadius: "8px",
                          background: isSelected ? "var(--orange-soft)" : "var(--paper-2)",
                          border: isSelected ? "1px solid var(--orange)" : "1px solid var(--line-soft)",
                          cursor: "pointer",
                          fontSize: "13px",
                        }}
                      >
                        <span className="mono muted" style={{ minWidth: "40px" }}>
                          t={e.time ?? "-"}
                        </span>
                        <span className="chip chip-sm" style={{ minWidth: "125px", justifyContent: "center" }}>
                          {e.type}
                        </span>
                        {e.entity_id && (
                          <span
                            className="chip"
                            style={{
                              background: colorFor(e.entity_id, pids),
                              color: "#fff",
                              padding: "2px 8px",
                            }}
                          >
                            {e.entity_id}
                          </span>
                        )}
                        <span style={{ flex: 1 }}>{e.message}</span>
                        {e.payload.ready_queue && (
                          <span className="small muted">
                            Queue: [{e.payload.ready_queue.join(", ")}]
                          </span>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
