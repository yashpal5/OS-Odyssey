import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import { colorFor, pct } from "../lib/format";
import type {
  AllocationAlgorithm,
  BlockSpec,
  MemoryAllocationResult,
  MemoryProcessSpec,
} from "../lib/types";

const PRESETS = {
  basic: {
    label: "MEM-01 Standard Benchmark (Blocks: 100, 500, 200)",
    blocks: [
      { block_id: "B1", size: 100 },
      { block_id: "B2", size: 500 },
      { block_id: "B3", size: 200 },
    ],
    processes: [
      { pid: "P1", size: 90 },
      { pid: "P2", size: 210 },
    ],
  },
  fragmentation: {
    label: "External Fragmentation Benchmark",
    blocks: [
      { block_id: "B1", size: 150 },
      { block_id: "B2", size: 300 },
      { block_id: "B3", size: 100 },
      { block_id: "B4", size: 250 },
    ],
    processes: [
      { pid: "P1", size: 260 },
      { pid: "P2", size: 120 },
      { pid: "P3", size: 220 },
      { pid: "P4", size: 90 },
    ],
  },
};

export const MemoryAllocationLab: React.FC = () => {
  const [algorithm, setAlgorithm] = useState<AllocationAlgorithm>("first_fit");
  const [blocks, setBlocks] = useState<BlockSpec[]>(PRESETS.basic.blocks);
  const [processes, setProcesses] = useState<MemoryProcessSpec[]>(PRESETS.basic.processes);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<MemoryAllocationResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const loadPreset = (key: keyof typeof PRESETS) => {
    setBlocks(PRESETS[key].blocks);
    setProcesses(PRESETS[key].processes);
  };

  const handleBlockChange = (idx: number, field: keyof BlockSpec, val: string) => {
    const updated = [...blocks];
    if (field === "block_id") {
      updated[idx] = { ...updated[idx], block_id: val };
    } else {
      const num = parseInt(val, 10);
      updated[idx] = { ...updated[idx], size: isNaN(num) ? 0 : num };
    }
    setBlocks(updated);
  };

  const handleProcessChange = (idx: number, field: keyof MemoryProcessSpec, val: string) => {
    const updated = [...processes];
    if (field === "pid") {
      updated[idx] = { ...updated[idx], pid: val };
    } else {
      const num = parseInt(val, 10);
      updated[idx] = { ...updated[idx], size: isNaN(num) ? 0 : num };
    }
    setProcesses(updated);
  };

  const addBlock = () => {
    setBlocks([...blocks, { block_id: `B${blocks.length + 1}`, size: 200 }]);
  };

  const removeBlock = (idx: number) => {
    if (blocks.length <= 1) return;
    setBlocks(blocks.filter((_, i) => i !== idx));
  };

  const addProcess = () => {
    setProcesses([...processes, { pid: `P${processes.length + 1}`, size: 100 }]);
  };

  const removeProcess = (idx: number) => {
    if (processes.length <= 1) return;
    setProcesses(processes.filter((_, i) => i !== idx));
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runMemoryAllocation({
        algorithm,
        blocks,
        processes,
      });
      setResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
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
          <span className="small muted">Unit 2</span>
        </div>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">LAB 02 · MEMORY MANAGEMENT</div>
            <h1 className="page-title">Contiguous Memory Allocation Laboratory</h1>
          </div>
          <div className="row">
            <Link to="/compare" className="btn btn-sm">
              Open in Comparison Workbench →
            </Link>
          </div>
        </div>
        <p className="lede">
          Simulate First Fit, Best Fit, and Worst Fit algorithms on variable-sized memory partition holes.
          Observe block partition splits, remaining capacity, allocation rejections, and external fragmentation.
        </p>
      </header>

      {/* 2-Column Workbench */}
      <div className="grid grid-2" style={{ gridTemplateColumns: "380px 1fr", alignItems: "start" }}>
        {/* Left Column: Config */}
        <div className="stack" style={{ gap: "18px" }}>
          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Workload Preset</h2>
            </div>
            <div className="field">
              <label htmlFor="preset-select">Preset Case:</label>
              <select
                id="preset-select"
                className="select"
                onChange={(e) => loadPreset(e.target.value as keyof typeof PRESETS)}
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
              <h2 className="panel-title">Algorithm</h2>
            </div>
            <div className="field">
              <label htmlFor="algo-select">Fit Strategy:</label>
              <select
                id="algo-select"
                className="select"
                value={algorithm}
                onChange={(e) => setAlgorithm(e.target.value as AllocationAlgorithm)}
              >
                <option value="first_fit">First Fit (first adequate hole)</option>
                <option value="best_fit">Best Fit (smallest adequate hole)</option>
                <option value="worst_fit">Worst Fit (largest hole)</option>
              </select>
            </div>
          </div>

          {/* Blocks Table */}
          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Memory Blocks / Holes</h2>
              <button className="btn btn-sm btn-ghost" onClick={addBlock}>
                + Add Block
              </button>
            </div>
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr>
                    <th>Block ID</th>
                    <th className="num">Capacity (KB)</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {blocks.map((b, idx) => (
                    <tr key={idx}>
                      <td>
                        <input
                          type="text"
                          className="input"
                          style={{ width: "80px", padding: "4px 6px" }}
                          value={b.block_id}
                          onChange={(e) => handleBlockChange(idx, "block_id", e.target.value)}
                        />
                      </td>
                      <td className="num">
                        <input
                          type="number"
                          min={1}
                          className="input"
                          style={{ width: "90px", padding: "4px 6px" }}
                          value={b.size}
                          onChange={(e) => handleBlockChange(idx, "size", e.target.value)}
                        />
                      </td>
                      <td>
                        <button
                          className="btn btn-sm btn-ghost"
                          style={{ color: "var(--red)", padding: "2px 6px" }}
                          onClick={() => removeBlock(idx)}
                          disabled={blocks.length <= 1}
                        >
                          ✕
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Processes Table */}
          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Process Requests</h2>
              <button className="btn btn-sm btn-ghost" onClick={addProcess}>
                + Add Process
              </button>
            </div>
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr>
                    <th>Process ID</th>
                    <th className="num">Required (KB)</th>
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
                          style={{ width: "80px", padding: "4px 6px" }}
                          value={p.pid}
                          onChange={(e) => handleProcessChange(idx, "pid", e.target.value)}
                        />
                      </td>
                      <td className="num">
                        <input
                          type="number"
                          min={1}
                          className="input"
                          style={{ width: "90px", padding: "4px 6px" }}
                          value={p.size}
                          onChange={(e) => handleProcessChange(idx, "size", e.target.value)}
                        />
                      </td>
                      <td>
                        <button
                          className="btn btn-sm btn-ghost"
                          style={{ color: "var(--red)", padding: "2px 6px" }}
                          onClick={() => removeProcess(idx)}
                          disabled={processes.length <= 1}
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
                {running ? "Simulating..." : "▶ Run Allocation"}
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Visualization & Results */}
        <div className="stack" style={{ gap: "20px" }}>
          {error && (
            <div className="alert alert-err">
              <div>
                <strong>Simulation Error [{error.code}]:</strong> {error.message}
              </div>
            </div>
          )}

          {!result && !error && (
            <div className="panel empty">
              <h3>Memory Workbench Ready</h3>
              <p className="small muted">
                Click <strong>Run Allocation</strong> to assign processes to partitions, inspect residual holes, and
                measure fragmentation.
              </p>
            </div>
          )}

          {result && (
            <>
              {/* Metrics Strip */}
              <div className="grid grid-3">
                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Allocation Success</div>
                  <div style={{ fontSize: "28px", fontWeight: "800", color: "var(--green)" }}>
                    {result.metrics.processes_allocated} / {result.metrics.processes_requested}
                  </div>
                  <div className="muted small">
                    {pct(result.metrics.allocation_success_rate)} successful
                  </div>
                </div>

                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Memory Utilization</div>
                  <div style={{ fontSize: "28px", fontWeight: "800", color: "var(--orange-ink)" }}>
                    {pct(result.metrics.memory_utilization)}
                  </div>
                  <div className="muted small">
                    {result.metrics.total_allocated} / {result.metrics.total_memory} KB
                  </div>
                </div>

                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">External Fragmentation</div>
                  <div
                    style={{
                      fontSize: "28px",
                      fontWeight: "800",
                      color: result.metrics.external_fragmentation > 0 ? "var(--red)" : "var(--muted)",
                    }}
                  >
                    {result.metrics.external_fragmentation} KB
                  </div>
                  <div className="muted small">
                    {result.metrics.processes_failed > 0
                      ? `${result.metrics.processes_failed} process failed to allocate`
                      : "No unallocated processes"}
                  </div>
                </div>
              </div>

              {/* Memory Partition Visual Map */}
              <div className="panel">
                <div className="panel-head">
                  <div>
                    <h2 className="panel-title">Memory Partition Status Map</h2>
                    <div className="panel-sub">
                      Visual partition layout showing allocated processes and internal residual free space
                    </div>
                  </div>
                  <div className="row">
                    <a href={api.exportUrl(result.run_id, "json")} download className="btn btn-sm btn-ghost">
                      Export JSON
                    </a>
                    <a href={api.exportUrl(result.run_id, "csv")} download className="btn btn-sm btn-ghost">
                      Export CSV
                    </a>
                  </div>
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: "14px", marginTop: "16px" }}>
                  {result.final_state.blocks.map((blk) => {
                    return (
                      <div
                        key={blk.block_id}
                        style={{
                          background: "var(--paper-2)",
                          border: "1px solid var(--line)",
                          borderRadius: "8px",
                          padding: "12px",
                        }}
                      >
                        <div className="row" style={{ justifyContent: "space-between", marginBottom: "8px" }}>
                          <div>
                            <strong>{blk.block_id}</strong> · Total Capacity: {blk.initial_size} KB
                          </div>
                          <span className="small muted">
                            Remaining Free: <strong>{blk.remaining_size} KB</strong>
                          </span>
                        </div>

                        {/* Capacity Bar */}
                        <div
                          style={{
                            display: "flex",
                            height: "36px",
                            borderRadius: "6px",
                            overflow: "hidden",
                            border: "1px solid var(--line)",
                            background: "#eae7dd",
                          }}
                        >
                          {blk.allocations.map((alloc) => (
                            <div
                              key={alloc.pid}
                              style={{
                                flex: `${alloc.size} 0 0%`,
                                background: colorFor(alloc.pid, pids),
                                color: "#fff",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "center",
                                fontWeight: 700,
                                fontSize: "12px",
                                borderRight: "1px solid rgba(255,255,255,0.4)",
                              }}
                              title={`${alloc.pid}: ${alloc.size} KB`}
                            >
                              {alloc.pid} ({alloc.size} KB)
                            </div>
                          ))}
                          {blk.remaining_size > 0 && (
                            <div
                              style={{
                                flex: `${blk.remaining_size} 0 0%`,
                                background: "#eae7dd",
                                color: "var(--muted)",
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "center",
                                fontSize: "11px",
                                fontStyle: "italic",
                              }}
                            >
                              Free ({blk.remaining_size} KB)
                            </div>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>

                {/* Assignment Table */}
                <div className="table-wrap" style={{ marginTop: "24px" }}>
                  <table className="data">
                    <thead>
                      <tr>
                        <th>Process</th>
                        <th className="num">Size Required</th>
                        <th>Status</th>
                        <th>Assigned Block</th>
                        <th className="num">Block Residual</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.final_state.assignments.map((a) => (
                        <tr key={a.pid}>
                          <td>
                            <strong>{a.pid}</strong>
                          </td>
                          <td className="num">{a.process_size} KB</td>
                          <td>
                            <span className={`chip ${a.allocated ? "chip-ok chip-dot" : "chip-err"}`}>
                              {a.allocated ? "Allocated" : "Rejected"}
                            </span>
                          </td>
                          <td>{a.block_id ?? "-"}</td>
                          <td className="num">
                            {a.remaining_block_size !== null ? `${a.remaining_block_size} KB` : "-"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
