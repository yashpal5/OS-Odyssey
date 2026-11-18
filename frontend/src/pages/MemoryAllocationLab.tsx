import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  LabHeader,
  LabTabs,
  MetricsGrid,
  ReviewQuestionsCard,
  TheoryFlowchartPanel,
} from "../components/lab";
import { api, ApiError } from "../lib/api";
import { colorFor } from "../lib/format";
import type {
  AllocationAlgorithm,
  BlockSpec,
  MemoryAllocationResult,
  MemoryProcessSpec,
} from "../lib/types";

const PRESETS = {
  basic: {
    label: "Standard Benchmark (Blocks: 100, 500, 200)",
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
  textbook: {
    label: "Textbook Comparison (100, 500, 200, 300, 600)",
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

const MEM_FLOWCHART = `flowchart TD
    Req["Process Requests Memory Block of Size S"] --> Search["Examine Available Free Holes in RAM"]
    Search --> Strategy{"Select Allocation Strategy"}
    Strategy -- First Fit --> FF["Scan holes from start;<br/>allocate FIRST hole with Size >= S"]
    Strategy -- Best Fit --> BF["Scan ALL holes;<br/>allocate SMALLEST hole with Size >= S"]
    Strategy -- Worst Fit --> WF["Scan ALL holes;<br/>allocate LARGEST hole (leaves biggest leftover)"]
    FF --> CheckHole{"Hole Found?"}
    BF --> CheckHole
    WF --> CheckHole
    CheckHole -- Yes --> Split["Allocate S KB to Process;<br/>Residual Hole = Size - S"]
    CheckHole -- No --> Fail["ALLOCATION FAILED<br/>(Check: Is Total Free Space >= S?<br/>If yes -> External Fragmentation!)"]
`;

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "Distinguish between Internal Fragmentation and External Fragmentation.",
    type: "conceptual" as const,
    modelAnswer:
      "Internal Fragmentation occurs when memory is allocated in fixed-size blocks and the requested process size is smaller than the allocated block; the unused space inside the partition is wasted. External Fragmentation occurs when total free memory across the system is sufficient to satisfy a request, but the memory is fragmented into non-contiguous holes.",
    keyTalkingPoints: [
      "Fixed partitioning suffers from internal fragmentation.",
      "Variable partitioning suffers from external fragmentation.",
      "Paging virtually eliminates external fragmentation.",
    ],
  },
  {
    id: "q2",
    question: "What is the 50-Percent Rule in contiguous memory allocation?",
    type: "viva" as const,
    modelAnswer:
      "Statistical analysis by Donald Knuth demonstrates that for First-Fit allocation, as the memory system stabilizes over repeated allocations and deallocations, for every N allocated blocks, approximately 0.5 N blocks are lost to external fragmentation. Consequently, one-third (33%) of memory may be unusable!",
    keyTalkingPoints: [
      "Mathematical formula: Free blocks ≈ 0.5 × Allocated blocks.",
      "Shows fundamental limitation of contiguous allocation without compaction.",
    ],
  },
  {
    id: "q3",
    question: "What is Compaction, and under what condition can an operating system perform it?",
    type: "viva" as const,
    modelAnswer:
      "Compaction shifts all allocated processes towards one end of physical memory to combine scattered free holes into one large contiguous block. It is ONLY possible if memory address binding is dynamic and performed at execution time using base/relocation registers.",
    keyTalkingPoints: [
      "High CPU and memory bus overhead (copying entire process address spaces).",
      "Impossible if address binding is static (compile time or load time).",
    ],
  },
  {
    id: "q4",
    question: "Why does Best-Fit often produce more external fragmentation than Worst-Fit in practice?",
    type: "conceptual" as const,
    modelAnswer:
      "Best-Fit searches for the tightest possible hole. The remaining residual space is typically tiny (e.g. 2 KB or 4 KB) — too small to satisfy any subsequent process request. In contrast, Worst-Fit allocates from the largest hole, leaving a substantial residual hole that remains useful for other processes.",
    keyTalkingPoints: [
      "Best-Fit creates many tiny useless slivers of memory.",
      "Worst-Fit requires scanning all holes and can prevent large processes from finding contiguous space later.",
    ],
  },
];

export const MemoryAllocationLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("simulator");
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
    const nextNum = blocks.length + 1;
    setBlocks([...blocks, { block_id: `B${nextNum}`, size: 100 }]);
  };

  const removeBlock = (idx: number) => {
    if (blocks.length <= 1) return;
    setBlocks(blocks.filter((_, i) => i !== idx));
  };

  const addProcess = () => {
    const nextNum = processes.length + 1;
    setProcesses([...processes, { pid: `P${nextNum}`, size: 100 }]);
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

  useEffect(() => {
    runSimulation();
  }, [algorithm]);

  const pids = processes.map((p) => p.pid);
  const totalMemory = blocks.reduce((acc, b) => acc + b.size, 0);

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 02"
        category="MEMORY MANAGEMENT"
        title="Contiguous Memory Allocation Workbench"
        description="Simulate and contrast dynamic storage allocation algorithms (First-Fit, Best-Fit, Worst-Fit), analyze physical memory layouts, and evaluate external fragmentation."
        theoryLessonId="contiguous-allocation"
        theoryLessonTitle="Contiguous Memory Allocation"
        learningObjectives={[
          "First-Fit vs Best-Fit vs Worst-Fit Algorithms",
          "External Fragmentation vs Internal Fragmentation",
          "Knuth's 50-Percent Rule in Practice",
          "Compaction Feasibility & Memory Relocation",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "simulator", label: "Allocation Workbench & RAM Map", icon: "🔬" },
          { id: "theory", label: "Theory & Flowchart", icon: "📖" },
          { id: "steptrace", label: "Allocation Event Trace", icon: "🔍", badge: result?.events.length },
          { id: "review", label: "Viva & Review Questions", icon: "📝", badge: REVIEW_QUESTIONS.length },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {error && (
        <div className="card" style={{ background: "#FEF2F2", borderColor: "#FCA5A5", color: "#991B1B" }}>
          <strong>Error [{error.code}]:</strong> {error.message}
        </div>
      )}

      {/* TAB 1: WORKBENCH & RAM MAP */}
      {activeTab === "simulator" && (
        <div className="stack" style={{ gap: "20px" }}>
          {/* Main 65% / 35% Grid */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "minmax(0, 2fr) minmax(320px, 1fr)",
              gap: "20px",
              alignItems: "start",
            }}
          >
            {/* Left 65%: Configuration and Memory Map */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Algorithm Strategy & Preset Controls */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <div className="eyebrow">ALLOCATION STRATEGY & BENCHMARK PRESETS</div>
                  <div className="row" style={{ gap: "6px", flexWrap: "wrap" }}>
                    <span className="small muted" style={{ fontSize: "11px", fontWeight: 700 }}>
                      PRESETS:
                    </span>
                    {Object.entries(PRESETS).map(([key, val]) => (
                      <button
                        key={key}
                        type="button"
                        className="btn btn-secondary small"
                        style={{ padding: "3px 8px", fontSize: "11px" }}
                        onClick={() => loadPreset(key as keyof typeof PRESETS)}
                      >
                        {val.label.split(" (")[0]}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="row" style={{ gap: "12px", alignItems: "center" }}>
                  <label className="stack" style={{ gap: "4px", flex: 1 }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      PLACEMENT ALGORITHM
                    </span>
                    <select
                      value={algorithm}
                      onChange={(e) => setAlgorithm(e.target.value as AllocationAlgorithm)}
                      style={{
                        padding: "8px 10px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        background: "var(--bg)",
                        fontWeight: 600,
                        fontSize: "13px",
                      }}
                    >
                      <option value="first_fit">First Fit (Fastest search, first hole that fits)</option>
                      <option value="best_fit">Best Fit (Smallest hole that fits; minimizes immediate waste)</option>
                      <option value="worst_fit">Worst Fit (Largest hole; leaves largest residual hole)</option>
                    </select>
                  </label>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={running}
                    onClick={runSimulation}
                    style={{ alignSelf: "flex-end", padding: "8px 18px", fontWeight: 700 }}
                  >
                    {running ? "Allocating..." : "Run Allocation ⚡"}
                  </button>
                </div>

                {/* Blocks & Processes Dual Tables */}
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "14px", marginTop: "4px" }}>
                  {/* Memory Blocks Configuration */}
                  <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
                    <div
                      style={{
                        background: "var(--bg)",
                        padding: "8px 12px",
                        borderBottom: "1px solid var(--border)",
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                      }}
                    >
                      <span style={{ fontWeight: 700, fontSize: "12px" }}>Physical Blocks ({blocks.length})</span>
                      <button
                        type="button"
                        className="btn btn-secondary small"
                        onClick={addBlock}
                        style={{ padding: "2px 8px", fontSize: "11px" }}
                      >
                        + Add Block
                      </button>
                    </div>
                    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px" }}>
                      <thead>
                        <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                          <th style={{ padding: "6px 10px" }}>Block ID</th>
                          <th style={{ padding: "6px 10px" }}>Size (KB)</th>
                          <th style={{ padding: "6px 10px", textAlign: "right" }}></th>
                        </tr>
                      </thead>
                      <tbody>
                        {blocks.map((b, idx) => (
                          <tr key={idx} style={{ borderBottom: "1px solid var(--border)" }}>
                            <td style={{ padding: "6px 10px" }}>
                              <input
                                type="text"
                                value={b.block_id}
                                onChange={(e) => handleBlockChange(idx, "block_id", e.target.value)}
                                style={{ width: "45px", padding: "2px 4px", fontSize: "11px", fontWeight: 700 }}
                              />
                            </td>
                            <td style={{ padding: "6px 10px" }}>
                              <input
                                type="number"
                                min={1}
                                value={b.size}
                                onChange={(e) => handleBlockChange(idx, "size", e.target.value)}
                                style={{ width: "65px", padding: "2px 4px", fontSize: "11px", fontFamily: "var(--font-mono, monospace)" }}
                              />
                            </td>
                            <td style={{ padding: "6px 10px", textAlign: "right" }}>
                              <button
                                type="button"
                                onClick={() => removeBlock(idx)}
                                disabled={blocks.length <= 1}
                                style={{ border: "none", background: "none", color: "#EF4444", cursor: "pointer", fontSize: "11px" }}
                              >
                                ✕
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {/* Processes Request Configuration */}
                  <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
                    <div
                      style={{
                        background: "var(--bg)",
                        padding: "8px 12px",
                        borderBottom: "1px solid var(--border)",
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                      }}
                    >
                      <span style={{ fontWeight: 700, fontSize: "12px" }}>Process Demands ({processes.length})</span>
                      <button
                        type="button"
                        className="btn btn-secondary small"
                        onClick={addProcess}
                        style={{ padding: "2px 8px", fontSize: "11px" }}
                      >
                        + Add Process
                      </button>
                    </div>
                    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px" }}>
                      <thead>
                        <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                          <th style={{ padding: "6px 10px" }}>Process</th>
                          <th style={{ padding: "6px 10px" }}>Demand (KB)</th>
                          <th style={{ padding: "6px 10px", textAlign: "right" }}></th>
                        </tr>
                      </thead>
                      <tbody>
                        {processes.map((p, idx) => (
                          <tr key={idx} style={{ borderBottom: "1px solid var(--border)" }}>
                            <td style={{ padding: "6px 10px" }}>
                              <input
                                type="text"
                                value={p.pid}
                                onChange={(e) => handleProcessChange(idx, "pid", e.target.value)}
                                style={{ width: "45px", padding: "2px 4px", fontSize: "11px", fontWeight: 700 }}
                              />
                            </td>
                            <td style={{ padding: "6px 10px" }}>
                              <input
                                type="number"
                                min={1}
                                value={p.size}
                                onChange={(e) => handleProcessChange(idx, "size", e.target.value)}
                                style={{ width: "65px", padding: "2px 4px", fontSize: "11px", fontFamily: "var(--font-mono, monospace)" }}
                              />
                            </td>
                            <td style={{ padding: "6px 10px", textAlign: "right" }}>
                              <button
                                type="button"
                                onClick={() => removeProcess(idx)}
                                disabled={processes.length <= 1}
                                style={{ border: "none", background: "none", color: "#EF4444", cursor: "pointer", fontSize: "11px" }}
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
              </div>

              {/* Physical Memory Allocation Map (Visual Diagram) */}
              {result && (
                <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <div className="eyebrow">PHYSICAL RAM PARTITION LAYOUT</div>
                      <div className="small muted">
                        Visualizing partition allocations, process occupancy, and remaining unallocated holes.
                      </div>
                    </div>
                    <span className="small muted" style={{ fontWeight: 700 }}>
                      Total Memory: {totalMemory} KB
                    </span>
                  </div>

                  {/* Memory Blocks Cards Grid */}
                  <div
                    style={{
                      display: "grid",
                      gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
                      gap: "12px",
                    }}
                  >
                    {result.final_state.blocks.map((b, bIdx) => {
                      const initialSize = b.initial_size;
                      const allocatedSize = initialSize - b.remaining_size;
                      const hasAllocations = b.allocations.length > 0;

                      return (
                        <div
                          key={bIdx}
                          style={{
                            border: "1px solid var(--border)",
                            borderRadius: "6px",
                            background: "var(--bg)",
                            padding: "12px",
                            display: "flex",
                            flexDirection: "column",
                            gap: "8px",
                          }}
                        >
                          <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                            <span style={{ fontWeight: 800, fontSize: "13px" }}>{b.block_id}</span>
                            <span className="small muted" style={{ fontFamily: "var(--font-mono, monospace)" }}>
                              {initialSize} KB Total
                            </span>
                          </div>

                          {/* Visual Partition Bar */}
                          <div
                            style={{
                              width: "100%",
                              height: "38px",
                              borderRadius: "4px",
                              overflow: "hidden",
                              display: "flex",
                              border: "1px solid var(--border)",
                              background: "#E2E8F0",
                            }}
                          >
                            {hasAllocations ? (
                              <>
                                {b.allocations.map((alloc, aIdx) => {
                                  const allocPct = initialSize > 0 ? (alloc.size / initialSize) * 100 : 0;
                                  return (
                                    <div
                                      key={aIdx}
                                      style={{
                                        width: `${allocPct}%`,
                                        height: "100%",
                                        background: colorFor(alloc.pid, pids),
                                        color: "#FFF",
                                        display: "flex",
                                        alignItems: "center",
                                        justifyContent: "center",
                                        fontWeight: 700,
                                        fontSize: "11px",
                                        borderRight: "1px solid rgba(255,255,255,0.4)",
                                      }}
                                      title={`${alloc.pid}: ${alloc.size} KB`}
                                    >
                                      {alloc.pid} ({alloc.size}K)
                                    </div>
                                  );
                                })}
                                {b.remaining_size > 0 && (
                                  <div
                                    style={{
                                      flex: 1,
                                      height: "100%",
                                      background: "#FEF3C7",
                                      color: "#92400E",
                                      display: "flex",
                                      alignItems: "center",
                                      justifyContent: "center",
                                      fontSize: "10px",
                                      fontWeight: 600,
                                    }}
                                    title={`Residual Free Hole: ${b.remaining_size} KB`}
                                  >
                                    +{b.remaining_size}K
                                  </div>
                                )}
                              </>
                            ) : (
                              <div
                                style={{
                                  width: "100%",
                                  height: "100%",
                                  display: "flex",
                                  alignItems: "center",
                                  justifyContent: "center",
                                  color: "#64748B",
                                  fontSize: "11px",
                                  fontWeight: 600,
                                }}
                              >
                                FREE HOLE ({b.remaining_size} KB)
                              </div>
                            )}
                          </div>

                          <div className="row" style={{ justifyContent: "space-between", fontSize: "11px" }}>
                            <span className="muted">Used / Free:</span>
                            <span style={{ fontWeight: 700, fontFamily: "var(--font-mono, monospace)" }}>
                              {allocatedSize} KB / {b.remaining_size} KB
                            </span>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* Allocation Status Pill List */}
                  <div style={{ marginTop: "8px", borderTop: "1px solid var(--border)", paddingTop: "12px" }}>
                    <div className="small muted" style={{ fontWeight: 700, marginBottom: "8px" }}>
                      PROCESS ALLOCATION OUTCOMES:
                    </div>
                    <div className="row" style={{ gap: "8px", flexWrap: "wrap" }}>
                      {result.final_state.assignments.map((asgn, aIdx) => (
                        <div
                          key={aIdx}
                          style={{
                            padding: "6px 12px",
                            borderRadius: "6px",
                            border: asgn.allocated ? "1px solid #86EFAC" : "1px solid #FCA5A5",
                            background: asgn.allocated ? "#F0FDF4" : "#FEF2F2",
                            fontSize: "12px",
                            display: "flex",
                            alignItems: "center",
                            gap: "8px",
                          }}
                        >
                          <span style={{ fontWeight: 700 }}>{asgn.pid} ({asgn.process_size} KB):</span>
                          {asgn.allocated ? (
                            <span style={{ color: "#166534", fontWeight: 600 }}>
                              ✓ Placed into Block {asgn.block_id} (Residual: {asgn.remaining_block_size} KB)
                            </span>
                          ) : (
                            <span style={{ color: "#991B1B", fontWeight: 600 }}>
                              ✕ NOT ALLOCATED (External Fragmentation)
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Right 35%: Metrics & Fragment Analysis */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Performance Metrics Grid */}
              {result && (
                <MetricsGrid
                  title="Memory Utilization Metrics"
                  columns="1fr 1fr"
                  metrics={[
                    {
                      label: "Allocated Space",
                      value: result.metrics.total_allocated,
                      unit: "KB",
                      formula: "Σ Process Sizes Placed",
                      trend: "good",
                      highlight: true,
                    },
                    {
                      label: "Free Memory",
                      value: result.metrics.total_free,
                      unit: "KB",
                      formula: "Remaining Holes",
                    },
                    {
                      label: "Memory Utilization",
                      value: `${Math.round(result.metrics.memory_utilization * 100)}%`,
                      formula: "Allocated / Total RAM",
                      trend: result.metrics.memory_utilization >= 0.7 ? "good" : "neutral",
                    },
                    {
                      label: "Unallocated Jobs",
                      value: result.metrics.unallocated_processes.length,
                      unit: "proc",
                      trend: result.metrics.unallocated_processes.length === 0 ? "good" : "bad",
                      trendNote:
                        result.metrics.unallocated_processes.length > 0
                          ? "Blocked by fragmentation"
                          : "All processes served",
                    },
                  ]}
                />
              )}

              {/* External Fragmentation Diagnostics Card */}
              {result && (
                <div
                  className="card stack"
                  style={{
                    gap: "10px",
                    padding: "16px",
                    background: result.metrics.unallocated_processes.length > 0 ? "#FFFBEB" : "#F8FAFC",
                    borderColor: result.metrics.unallocated_processes.length > 0 ? "#FCD34D" : "var(--border)",
                  }}
                >
                  <div className="eyebrow" style={{ color: "#92400E" }}>
                    FRAGMENTATION DIAGNOSTICS
                  </div>
                  {result.metrics.unallocated_processes.length > 0 ? (
                    <div style={{ fontSize: "13px", lineHeight: "1.6" }}>
                      <p style={{ margin: "0 0 6px 0", fontWeight: 600 }}>
                        ⚠️ External Fragmentation Detected!
                      </p>
                      <p style={{ margin: 0, color: "var(--muted)" }}>
                        Total free memory is <strong>{result.metrics.total_free} KB</strong>.
                        However, process(es){" "}
                        <strong>{result.metrics.unallocated_processes.join(", ")}</strong> could not be allocated
                        because free memory is partitioned into smaller non-contiguous holes.
                      </p>
                      <div
                        style={{
                          marginTop: "8px",
                          padding: "6px 10px",
                          background: "#FEF3C7",
                          borderRadius: "4px",
                          fontWeight: 600,
                          fontSize: "11px",
                          color: "#92400E",
                        }}
                      >
                        Solution: Dynamic Compaction or Paging
                      </div>
                    </div>
                  ) : (
                    <div style={{ fontSize: "13px", color: "#166534", fontWeight: 600 }}>
                      ✓ All requested processes successfully accommodated without external fragmentation failure.
                    </div>
                  )}
                </div>
              )}

              {/* Algorithm Profile Card */}
              <div className="card stack" style={{ gap: "8px", padding: "16px" }}>
                <div className="eyebrow">ALGORITHM PROFILE</div>
                <div style={{ fontSize: "14px", fontWeight: 700 }}>
                  {algorithm === "first_fit" && "First-Fit Strategy"}
                  {algorithm === "best_fit" && "Best-Fit Strategy"}
                  {algorithm === "worst_fit" && "Worst-Fit Strategy"}
                </div>
                <p className="small muted" style={{ margin: 0, lineHeight: "1.5" }}>
                  {algorithm === "first_fit" &&
                    "Scans the free list from the beginning and allocates the first hole that is large enough. Fast execution; tends to leave small fragments at beginning of memory."}
                  {algorithm === "best_fit" &&
                    "Scans the entire list to locate the smallest hole that is large enough. Leaves the smallest leftover space, which often produces useless tiny fragments."}
                  {algorithm === "worst_fit" &&
                    "Allocates the largest available hole. The leftover residual hole is often large enough to be useful for subsequent processes, but large requests may fail later."}
                </p>
                <div style={{ marginTop: "6px" }}>
                  <Link
                    to="/syllabus/contiguous-allocation"
                    className="small"
                    style={{ color: "var(--accent)", fontWeight: 700, textDecoration: "none" }}
                  >
                    📖 Read full theoretical derivation →
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: THEORY & FLOWCHART */}
      {activeTab === "theory" && (
        <TheoryFlowchartPanel
          aim="To study, implement, and compare dynamic memory allocation techniques (First-Fit, Best-Fit, Worst-Fit) and examine the occurrence of internal and external fragmentation."
          prerequisites={[
            "Logical address space vs Physical address space",
            "Relocation and limit registers",
            "Variable partitioning vs Fixed partitioning",
          ]}
          algorithmDescription="When a process requests memory, the memory manager searches the list of available free holes. Depending on the policy (First Fit, Best Fit, or Worst Fit), a suitable hole is chosen and partitioned. The unallocated residual portion remains in the free list as a smaller hole."
          pseudocode={`// First Fit Algorithm
for each Process P in Process_List:
    allocated = false
    for each Block B in Free_Blocks:
        if B.size >= P.size:
            allocate(B, P)
            B.size = B.size - P.size
            allocated = true
            break
    if not allocated:
        mark_failed(P, "EXTERNAL_FRAGMENTATION")`}
          flowchartMermaid={MEM_FLOWCHART}
          formulas={[
            {
              name: "External Fragmentation Condition",
              formula: "Total Free Memory >= Process Demand AND Max Contiguous Hole < Process Demand",
              note: "Process is starved despite sufficient gross capacity.",
            },
            {
              name: "Knuth's 50-Percent Rule",
              formula: "Number of Free Holes ≈ 0.5 × Number of Allocated Blocks",
              note: "Approximately one-third of physical memory is lost to fragmentation.",
            },
            {
              name: "Memory Utilization",
              formula: "Utilization = (Σ Allocated Process Sizes / Total Memory) × 100%",
            },
          ]}
          pitfalls={[
            "Do not confuse Internal and External fragmentation in university answers: Fixed partitioning causes internal fragmentation; dynamic/variable partitioning causes external fragmentation.",
            "Compaction cannot be executed if processes use compile-time or load-time absolute memory address binding.",
            "Worst-Fit is not always worse than Best-Fit: Best-Fit produces tiny unusable memory slivers, whereas Worst-Fit leaves larger fragments.",
          ]}
          complexity={{
            time: algorithm === "first_fit" ? "O(n)" : "O(n log n)",
            space: "O(n)",
            preemptive: false,
          }}
        />
      )}

      {/* TAB 3: STEP-BY-STEP EXECUTION TRACE */}
      {activeTab === "steptrace" && result && (
        <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
          <div className="eyebrow">DISCRETE ALLOCATION STEP LOG ({result.events.length} Events)</div>
          <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
              <thead>
                <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                  <th style={{ padding: "8px 12px" }}>Seq #</th>
                  <th style={{ padding: "8px 12px" }}>Event Type</th>
                  <th style={{ padding: "8px 12px" }}>Entity</th>
                  <th style={{ padding: "8px 12px" }}>Message</th>
                </tr>
              </thead>
              <tbody>
                {result.events.map((ev, idx) => (
                  <tr key={idx} style={{ borderBottom: "1px solid var(--border)" }}>
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      #{ev.seq}
                    </td>
                    <td style={{ padding: "8px 12px" }}>
                      <span className="badge small" style={{ textTransform: "uppercase" }}>
                        {ev.type}
                      </span>
                    </td>
                    <td style={{ padding: "8px 12px", fontWeight: 700 }}>
                      {ev.entity_id ?? "MEMORY_MGR"}
                    </td>
                    <td style={{ padding: "8px 12px" }}>
                      {ev.message}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 4: REVIEW & VIVA QUESTIONS */}
      {activeTab === "review" && (
        <ReviewQuestionsCard
          title="CONTIGUOUS ALLOCATION VIVA & EXAM REVIEW QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
