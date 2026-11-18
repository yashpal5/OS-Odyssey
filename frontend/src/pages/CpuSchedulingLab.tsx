import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  LabHeader,
  LabTabs,
  MetricsGrid,
  ReviewQuestionsCard,
  SimulationToolbar,
  TheoryFlowchartPanel,
} from "../components/lab";
import { api, ApiError } from "../lib/api";
import { colorFor } from "../lib/format";
import type { CpuAlgorithm, CpuResult, PriorityOrder, ProcessSpec } from "../lib/types";

const PRESETS: Record<
  string,
  { label: string; quantum: number; priorityOrder: PriorityOrder; processes: ProcessSpec[] }
> = {
  basic: {
    label: "3 Staggered Processes (Standard)",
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
  convoy: {
    label: "Convoy Effect Demo (Long job first)",
    quantum: 2,
    priorityOrder: "lower_first",
    processes: [
      { pid: "P1", arrival_time: 0, burst_time: 24, priority: 3 },
      { pid: "P2", arrival_time: 0, burst_time: 3, priority: 1 },
      { pid: "P3", arrival_time: 0, burst_time: 3, priority: 2 },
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
};

const CPU_FLOWCHART = `flowchart TD
    Start["Process Arrives in Ready Queue"] --> Check{"Is CPU Idle?"}
    Check -- Yes --> Dispatch["Short-Term Scheduler Dispatches Process"]
    Check -- No --> PreemptCheck{"Is Algorithm Preemptive?<br/>(SRTF / RR / Priority)"}
    PreemptCheck -- Yes --> Compare{"New Process higher priority / shorter burst / quantum expired?"}
    Compare -- Yes --> Switch["Preempt Current -> Context Switch -> Dispatch New"]
    Compare -- No --> Run["Current Process Continues Execution"]
    PreemptCheck -- No --> Run
    Dispatch --> Run
    Run --> Terminate{"CPU Burst Completed?"}
    Terminate -- Yes --> Exit["Process Finishes (Record CT, TAT, WT)"]
    Terminate -- No --> Ready["Return to Ready Queue (or Wait on I/O)"]
`;

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "Why is non-preemptive Shortest Job First (SJF) provably optimal for minimizing average waiting time?",
    type: "conceptual" as const,
    modelAnswer:
      "By scheduling the process with the smallest burst time first, its short burst duration is factored into the waiting times of fewer subsequent processes. Mathematically, moving smaller burst durations earlier minimizes the cumulative sum of waiting times.",
    keyTalkingPoints: [
      "Provably minimum sum of waiting times when all processes are available.",
      "Difficult to implement in general-purpose OS because next CPU burst cannot be predicted with 100% certainty (estimated via exponential smoothing).",
    ],
  },
  {
    id: "q2",
    question: "What is the Convoy Effect in FCFS scheduling, and which metric does it degrade most severely?",
    type: "viva" as const,
    modelAnswer:
      "The Convoy Effect occurs when a CPU-bound process with a huge burst time holds the CPU while several I/O-bound processes with tiny burst times sit idle in the Ready Queue. This causes average waiting time and device utilization to degrade dramatically.",
    keyTalkingPoints: [
      "I/O devices remain idle while CPU-bound job runs.",
      "CPU sits idle when the CPU-bound job finally waits on disk I/O.",
      "Preemptive schedulers (Round Robin, SRTF) solve this by limiting slice duration.",
    ],
  },
  {
    id: "q3",
    question: "What happens to Round Robin scheduling when the time quantum q is made extremely large (q → ∞)?",
    type: "numerical" as const,
    modelAnswer:
      "As the time quantum approaches infinity, every process finishes its entire CPU burst without being preempted. Consequently, Round Robin degenerates into First-Come, First-Served (FCFS) scheduling.",
    keyTalkingPoints: [
      "If q is too large: Round Robin becomes FCFS.",
      "If q is too small: Context-switch overhead dominates execution time, reducing CPU throughput.",
      "Rule of thumb: 80% of CPU bursts should be shorter than the time quantum.",
    ],
  },
  {
    id: "q4",
    question: "How does Aging resolve the starvation problem in Priority and SJF scheduling?",
    type: "viva" as const,
    modelAnswer:
      "Aging periodically increments the priority of processes that spend extended durations waiting in the ready queue. Over time, even the lowest-priority process will reach the highest priority and obtain CPU execution time.",
    keyTalkingPoints: [
      "Guarantees bounded waiting time.",
      "Prevents indefinite postponement in busy multi-user systems.",
    ],
  },
];

export const CpuSchedulingLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("simulator");
  const [algorithm, setAlgorithm] = useState<CpuAlgorithm>("round_robin");
  const [quantum, setQuantum] = useState<number>(2);
  const [priorityOrder, setPriorityOrder] = useState<PriorityOrder>("lower_first");
  const [processes, setProcesses] = useState<ProcessSpec[]>(PRESETS.basic.processes);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<CpuResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  // Playback state
  const [currentEventIdx, setCurrentEventIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [playbackSpeed, setPlaybackSpeed] = useState<number>(1); // 0.5x, 1x, 2x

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
    setProcesses([
      ...processes,
      { pid: `P${nextNum}`, arrival_time: nextNum - 1, burst_time: 3, priority: nextNum },
    ]);
  };

  const removeProcess = (idx: number) => {
    if (processes.length <= 1) return;
    setProcesses(processes.filter((_, i) => i !== idx));
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    setIsPlaying(false);
    setCurrentEventIdx(0);
    try {
      const res = await api.runCpu({
        algorithm,
        processes,
        quantum: algorithm === "round_robin" ? quantum : undefined,
        priority_order: algorithm.includes("priority") ? priorityOrder : undefined,
      });
      setResult(res);
      setCurrentEventIdx(0);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  // Run on mount
  useEffect(() => {
    runSimulation();
  }, [algorithm, quantum, priorityOrder]);

  // Playback timer
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | null = null;
    const delay = Math.round(800 / playbackSpeed);

    if (isPlaying && result && currentEventIdx < result.events.length - 1) {
      timer = setTimeout(() => {
        setCurrentEventIdx((prev) => prev + 1);
      }, delay);
    } else if (isPlaying && result && currentEventIdx >= result.events.length - 1) {
      setIsPlaying(false);
    }
    return () => {
      if (timer) clearTimeout(timer);
    };
  }, [isPlaying, currentEventIdx, result, playbackSpeed]);

  const pids = processes.map((p) => p.pid);
  const activeEvent = result?.events[currentEventIdx];
  const totalEvents = result ? result.events.length - 1 : 0;

  // Active time cursor in simulation
  const currentTime = activeEvent?.time ?? 0;

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 01"
        category="PROCESS SCHEDULING"
        title="CPU Scheduling Algorithm Workbench"
        description="Simulate, step through, and analyze CPU scheduling algorithms (FCFS, SJF, SRTF, Round Robin, Priority) through interactive Gantt timelines and discrete execution traces."
        theoryLessonId="cpu-scheduling"
        theoryLessonTitle="CPU Scheduling Algorithms"
        learningObjectives={[
          "Gantt Chart Construction",
          "Turnaround Time & Waiting Time Formulas",
          "Preemptive vs Non-Preemptive Preemption",
          "Convoy Effect & Time Quantum Dynamics",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "simulator", label: "Workbench & Timeline", icon: "📊" },
          { id: "theory", label: "Theory & Flowchart", icon: "📖" },
          { id: "steptrace", label: "Execution Trace", icon: "🔍", badge: result?.events.length },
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

      {/* TAB 1: WORKBENCH & TIMELINE */}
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
            {/* Left 65%: Algorithm Configuration & Process Workload Table */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Configuration Controls Bar */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <div className="eyebrow">ALGORITHM & WORKLOAD CONFIGURATION</div>
                  {/* Preset Pills */}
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
                        onClick={() => loadPreset(key)}
                      >
                        {val.label.split(" (")[0]}
                      </button>
                    ))}
                  </div>
                </div>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
                    gap: "12px",
                  }}
                >
                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      SCHEDULING ALGORITHM
                    </span>
                    <select
                      value={algorithm}
                      onChange={(e) => setAlgorithm(e.target.value as CpuAlgorithm)}
                      style={{
                        padding: "8px 10px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        background: "var(--bg)",
                        fontWeight: 600,
                        fontSize: "13px",
                      }}
                    >
                      <option value="fcfs">First-Come, First-Served (FCFS)</option>
                      <option value="sjf">Shortest Job First (Non-preemptive)</option>
                      <option value="srtf">Shortest Remaining Time First (SRTF)</option>
                      <option value="round_robin">Round Robin (RR)</option>
                      <option value="priority">Priority (Non-preemptive)</option>
                      <option value="priority_preemptive">Priority (Preemptive)</option>
                    </select>
                  </label>

                  {algorithm === "round_robin" && (
                    <label className="stack" style={{ gap: "4px" }}>
                      <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                        TIME QUANTUM (q)
                      </span>
                      <input
                        type="number"
                        min={1}
                        max={20}
                        value={quantum}
                        onChange={(e) => setQuantum(Math.max(1, parseInt(e.target.value, 10) || 1))}
                        style={{
                          padding: "8px 10px",
                          borderRadius: "6px",
                          border: "1px solid var(--border)",
                          background: "var(--bg)",
                          fontSize: "13px",
                          fontFamily: "var(--font-mono, monospace)",
                        }}
                      />
                    </label>
                  )}

                  {algorithm.includes("priority") && (
                    <label className="stack" style={{ gap: "4px" }}>
                      <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                        PRIORITY INTERPRETATION
                      </span>
                      <select
                        value={priorityOrder}
                        onChange={(e) => setPriorityOrder(e.target.value as PriorityOrder)}
                        style={{
                          padding: "8px 10px",
                          borderRadius: "6px",
                          border: "1px solid var(--border)",
                          background: "var(--bg)",
                          fontWeight: 600,
                          fontSize: "13px",
                        }}
                      >
                        <option value="lower_first">Lower integer = Higher priority (Unix style)</option>
                        <option value="higher_first">Higher integer = Higher priority</option>
                      </select>
                    </label>
                  )}
                </div>

                {/* Workload Process Table */}
                <div style={{ marginTop: "4px" }}>
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center", marginBottom: "8px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      PROCESS WORKLOAD TABLE ({processes.length} Processes)
                    </span>
                    <button
                      type="button"
                      className="btn btn-secondary small"
                      onClick={addProcess}
                      style={{ padding: "4px 10px", fontSize: "11px" }}
                    >
                      + Add Process
                    </button>
                  </div>

                  <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
                    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                      <thead>
                        <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                          <th style={{ padding: "8px 12px" }}>Process</th>
                          <th style={{ padding: "8px 12px" }}>Arrival Time (AT)</th>
                          <th style={{ padding: "8px 12px" }}>Burst Time (BT)</th>
                          {algorithm.includes("priority") && <th style={{ padding: "8px 12px" }}>Priority</th>}
                          <th style={{ padding: "8px 12px", textAlign: "right" }}>Action</th>
                        </tr>
                      </thead>
                      <tbody>
                        {processes.map((p, idx) => (
                          <tr key={idx} style={{ borderBottom: "1px solid var(--border)" }}>
                            <td style={{ padding: "8px 12px" }}>
                              <div className="row" style={{ gap: "6px", alignItems: "center" }}>
                                <span
                                  style={{
                                    display: "inline-block",
                                    width: "12px",
                                    height: "12px",
                                    borderRadius: "3px",
                                    background: colorFor(p.pid, pids),
                                  }}
                                />
                                <input
                                  type="text"
                                  value={p.pid}
                                  onChange={(e) => handleProcessChange(idx, "pid", e.target.value)}
                                  style={{
                                    width: "50px",
                                    padding: "4px 6px",
                                    borderRadius: "4px",
                                    border: "1px solid var(--border)",
                                    fontWeight: 700,
                                    fontSize: "12px",
                                  }}
                                />
                              </div>
                            </td>
                            <td style={{ padding: "8px 12px" }}>
                              <input
                                type="number"
                                min={0}
                                value={p.arrival_time}
                                onChange={(e) => handleProcessChange(idx, "arrival_time", e.target.value)}
                                style={{
                                  width: "60px",
                                  padding: "4px 6px",
                                  borderRadius: "4px",
                                  border: "1px solid var(--border)",
                                  fontSize: "12px",
                                  fontFamily: "var(--font-mono, monospace)",
                                }}
                              />
                            </td>
                            <td style={{ padding: "8px 12px" }}>
                              <input
                                type="number"
                                min={1}
                                value={p.burst_time}
                                onChange={(e) => handleProcessChange(idx, "burst_time", e.target.value)}
                                style={{
                                  width: "60px",
                                  padding: "4px 6px",
                                  borderRadius: "4px",
                                  border: "1px solid var(--border)",
                                  fontSize: "12px",
                                  fontFamily: "var(--font-mono, monospace)",
                                }}
                              />
                            </td>
                            {algorithm.includes("priority") && (
                              <td style={{ padding: "8px 12px" }}>
                                <input
                                  type="number"
                                  value={p.priority ?? 1}
                                  onChange={(e) => handleProcessChange(idx, "priority", e.target.value)}
                                  style={{
                                    width: "60px",
                                    padding: "4px 6px",
                                    borderRadius: "4px",
                                    border: "1px solid var(--border)",
                                    fontSize: "12px",
                                    fontFamily: "var(--font-mono, monospace)",
                                  }}
                                />
                              </td>
                            )}
                            <td style={{ padding: "8px 12px", textAlign: "right" }}>
                              <button
                                type="button"
                                className="btn btn-secondary small"
                                onClick={() => removeProcess(idx)}
                                disabled={processes.length <= 1}
                                style={{ padding: "2px 8px", fontSize: "11px", color: "#EF4444" }}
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

                <div className="row" style={{ justifyContent: "flex-end", marginTop: "4px" }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={running}
                    onClick={runSimulation}
                    style={{ padding: "8px 18px", fontWeight: 700 }}
                  >
                    {running ? "Simulating..." : "Execute Simulation ⚡"}
                  </button>
                </div>
              </div>

              {/* Gantt Chart & Interactive Playback Visualizer */}
              {result && (
                <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <div className="eyebrow">VISUAL GANTT TIMELINE</div>
                      <div className="small muted">
                        Hover or step through time to inspect process execution segments and idle periods.
                      </div>
                    </div>
                    {/* Time cursor badge */}
                    <div
                      style={{
                        fontFamily: "var(--font-mono, monospace)",
                        fontSize: "12px",
                        fontWeight: 700,
                        padding: "4px 8px",
                        background: "var(--bg)",
                        borderRadius: "4px",
                        border: "1px solid var(--border)",
                      }}
                    >
                      t = <strong style={{ color: "var(--accent)" }}>{currentTime}</strong> ms
                    </div>
                  </div>

                  {/* Visual Gantt Bar */}
                  <div
                    style={{
                      display: "flex",
                      width: "100%",
                      height: "44px",
                      borderRadius: "6px",
                      overflow: "hidden",
                      border: "1px solid var(--border)",
                      boxShadow: "inset 0 1px 2px rgba(0,0,0,0.06)",
                    }}
                  >
                    {result.final_state.gantt.map((seg, sIdx) => {
                      const totalSpan =
                        result.final_state.gantt[result.final_state.gantt.length - 1].end || 1;
                      const segDuration = seg.end - seg.start;
                      const segWidthPct = (segDuration / totalSpan) * 100;
                      const isCurrentSeg = currentTime >= seg.start && currentTime < seg.end;

                      return (
                        <div
                          key={sIdx}
                          style={{
                            width: `${segWidthPct}%`,
                            height: "100%",
                            background: seg.idle ? "#E2E8F0" : colorFor(seg.pid ?? "idle", pids),
                            color: seg.idle ? "#64748B" : "#FFFFFF",
                            display: "flex",
                            flexDirection: "column",
                            justifyContent: "center",
                            alignItems: "center",
                            fontSize: "12px",
                            fontWeight: 700,
                            position: "relative",
                            borderRight: "1px solid rgba(255,255,255,0.4)",
                            outline: isCurrentSeg ? "3px solid var(--accent)" : "none",
                            zIndex: isCurrentSeg ? 2 : 1,
                            transition: "all 0.2s ease",
                          }}
                          title={`${seg.pid ?? "IDLE"}: [${seg.start}..${seg.end}]`}
                        >
                          <span>{seg.pid ?? "IDLE"}</span>
                          <span style={{ fontSize: "9px", opacity: 0.85 }}>{segDuration}ms</span>
                        </div>
                      );
                    })}
                  </div>

                  {/* Time Ticks */}
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      fontFamily: "var(--font-mono, monospace)",
                      fontSize: "11px",
                      color: "var(--muted)",
                      padding: "0 2px",
                    }}
                  >
                    <span>0</span>
                    {result.final_state.gantt.map((seg, sIdx) => (
                      <span key={sIdx}>{seg.end}</span>
                    ))}
                  </div>

                  {/* Standardized Simulation Playback Toolbar */}
                  <SimulationToolbar
                    currentStep={currentEventIdx}
                    totalSteps={totalEvents}
                    isPlaying={isPlaying}
                    onPlayPause={() => setIsPlaying(!isPlaying)}
                    onFirst={() => setCurrentEventIdx(0)}
                    onPrev={() => setCurrentEventIdx((prev) => Math.max(0, prev - 1))}
                    onNext={() => setCurrentEventIdx((prev) => Math.min(totalEvents, prev + 1))}
                    onLast={() => setCurrentEventIdx(totalEvents)}
                    onReset={() => {
                      setIsPlaying(false);
                      setCurrentEventIdx(0);
                    }}
                    speed={playbackSpeed}
                    onSpeedChange={setPlaybackSpeed}
                    onSeek={(s) => setCurrentEventIdx(s)}
                  />
                </div>
              )}

              {/* Process Detailed Metrics Table */}
              {result && (
                <div className="card stack" style={{ gap: "10px", padding: "18px" }}>
                  <div className="eyebrow">PER-PROCESS COMPUTED RESULTS TABLE</div>
                  <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
                    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                      <thead>
                        <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                          <th style={{ padding: "8px 10px" }}>Process</th>
                          <th style={{ padding: "8px 10px" }}>Arrival (AT)</th>
                          <th style={{ padding: "8px 10px" }}>Burst (BT)</th>
                          <th style={{ padding: "8px 10px" }}>Completion (CT)</th>
                          <th style={{ padding: "8px 10px" }}>Turnaround (TAT)</th>
                          <th style={{ padding: "8px 10px" }}>Waiting (WT)</th>
                          <th style={{ padding: "8px 10px" }}>Response (RT)</th>
                        </tr>
                      </thead>
                      <tbody>
                        {result.metrics.per_process.map((pm, idx) => (
                          <tr key={idx} style={{ borderBottom: "1px solid var(--border)" }}>
                            <td style={{ padding: "8px 10px", fontWeight: 700 }}>
                              <span
                                style={{
                                  display: "inline-block",
                                  width: "10px",
                                  height: "10px",
                                  borderRadius: "2px",
                                  background: colorFor(pm.pid, pids),
                                  marginRight: "6px",
                                }}
                              />
                              {pm.pid}
                            </td>
                            <td style={{ padding: "8px 10px", fontFamily: "var(--font-mono, monospace)" }}>
                              {pm.arrival_time}
                            </td>
                            <td style={{ padding: "8px 10px", fontFamily: "var(--font-mono, monospace)" }}>
                              {pm.burst_time}
                            </td>
                            <td style={{ padding: "8px 10px", fontFamily: "var(--font-mono, monospace)", fontWeight: 700 }}>
                              {pm.completion_time}
                            </td>
                            <td style={{ padding: "8px 10px", fontFamily: "var(--font-mono, monospace)", color: "var(--accent)", fontWeight: 700 }}>
                              {pm.turnaround_time}
                            </td>
                            <td style={{ padding: "8px 10px", fontFamily: "var(--font-mono, monospace)", color: "#3B82F6", fontWeight: 700 }}>
                              {pm.waiting_time}
                            </td>
                            <td style={{ padding: "8px 10px", fontFamily: "var(--font-mono, monospace)" }}>
                              {pm.response_time}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <div className="small muted" style={{ fontSize: "11px" }}>
                    Formula reminders: <strong>TAT = CT − AT</strong> &nbsp;|&nbsp; <strong>WT = TAT − BT</strong> &nbsp;|&nbsp; <strong>RT = FirstStart − AT</strong>
                  </div>
                </div>
              )}
            </div>

            {/* Right 35%: Supporting Information & Live State Panel */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Overall Averages Metric Grid */}
              {result && (
                <MetricsGrid
                  title="Summary Performance Metrics"
                  columns="1fr 1fr"
                  metrics={[
                    {
                      label: "Avg Waiting Time",
                      value: result.metrics.averages.waiting_time,
                      unit: "ms",
                      formula: "Avg(WT) = Σ WT / n",
                      trend: result.metrics.averages.waiting_time < 10 ? "good" : "neutral",
                      highlight: true,
                    },
                    {
                      label: "Avg Turnaround",
                      value: result.metrics.averages.turnaround_time,
                      unit: "ms",
                      formula: "Avg(TAT) = Σ TAT / n",
                    },
                    {
                      label: "Avg Response",
                      value: result.metrics.averages.response_time,
                      unit: "ms",
                      formula: "Avg(RT) = Σ RT / n",
                    },
                    {
                      label: "CPU Utilization",
                      value: `${Math.round(result.metrics.cpu_utilization * 100)}%`,
                      formula: "Busy Time / Total Span",
                      trend: result.metrics.cpu_utilization >= 0.8 ? "good" : "neutral",
                    },
                  ]}
                />
              )}

              {/* Live State Inspector */}
              <div className="card stack" style={{ gap: "10px", padding: "16px" }}>
                <div className="eyebrow" style={{ color: "var(--accent)" }}>
                  STEP STATE INSPECTOR (STEP {currentEventIdx})
                </div>

                {activeEvent ? (
                  <div className="stack" style={{ gap: "8px" }}>
                    <div
                      style={{
                        padding: "8px 12px",
                        background: "var(--bg)",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        fontSize: "13px",
                      }}
                    >
                      <div className="small muted" style={{ fontWeight: 700 }}>
                        EVENT ACTION:
                      </div>
                      <div style={{ fontWeight: 700, color: "var(--ink)", marginTop: "2px" }}>
                        {activeEvent.message}
                      </div>
                    </div>

                    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "8px" }}>
                      <div style={{ padding: "8px 10px", background: "var(--bg)", borderRadius: "4px", border: "1px solid var(--border)" }}>
                        <div className="small muted">CPU OCCUPANT:</div>
                        <div style={{ fontWeight: 800, fontSize: "14px", marginTop: "2px" }}>
                          {activeEvent.entity_id ?? "IDLE"}
                        </div>
                      </div>
                      <div style={{ padding: "8px 10px", background: "var(--bg)", borderRadius: "4px", border: "1px solid var(--border)" }}>
                        <div className="small muted">SIMULATION TIME:</div>
                        <div style={{ fontWeight: 800, fontSize: "14px", marginTop: "2px", fontFamily: "var(--font-mono, monospace)" }}>
                          {activeEvent.time ?? 0} ms
                        </div>
                      </div>
                    </div>

                    {activeEvent.payload?.ready_queue && (
                      <div style={{ padding: "8px 10px", background: "var(--bg)", borderRadius: "4px", border: "1px solid var(--border)" }}>
                        <div className="small muted" style={{ marginBottom: "4px" }}>
                          READY QUEUE:
                        </div>
                        <div className="row" style={{ gap: "4px", flexWrap: "wrap" }}>
                          {(activeEvent.payload.ready_queue as string[]).length > 0 ? (
                            (activeEvent.payload.ready_queue as string[]).map((pid, qIdx) => (
                              <span
                                key={qIdx}
                                className="badge"
                                style={{
                                  background: colorFor(pid, pids),
                                  color: "#FFF",
                                  fontWeight: 700,
                                }}
                              >
                                {pid}
                              </span>
                            ))
                          ) : (
                            <span className="small muted">Empty Queue</span>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="small muted">Run simulation to inspect active state.</div>
                )}
              </div>

              {/* Academic Profile Card */}
              <div className="card stack" style={{ gap: "8px", padding: "16px" }}>
                <div className="eyebrow">ALGORITHM PROFILE</div>
                <div style={{ fontSize: "14px", fontWeight: 700 }}>
                  {algorithm === "fcfs" && "First-Come, First-Served"}
                  {algorithm === "sjf" && "Shortest Job First (Non-preemptive)"}
                  {algorithm === "srtf" && "Shortest Remaining Time First"}
                  {algorithm === "round_robin" && `Round Robin (q = ${quantum}ms)`}
                  {algorithm === "priority" && "Priority (Non-preemptive)"}
                  {algorithm === "priority_preemptive" && "Priority (Preemptive)"}
                </div>
                <p className="small muted" style={{ margin: 0, lineHeight: "1.5" }}>
                  {algorithm === "fcfs" && "Simplest scheduler. Subject to Convoy Effect if a CPU-bound process arrives before I/O-bound processes."}
                  {algorithm === "sjf" && "Optimal average waiting time when all jobs are known in advance. Can cause starvation for long jobs."}
                  {algorithm === "srtf" && "Preemptive variant of SJF. Preempts when newly arrived job has smaller remaining burst than running process."}
                  {algorithm === "round_robin" && "Fair time-sliced scheduler. Balances response time; performance depends heavily on quantum size."}
                  {algorithm.includes("priority") && "Allocates CPU to highest priority process. Solves responsiveness for urgent tasks; requires aging to avoid starvation."}
                </p>
                <div style={{ marginTop: "6px" }}>
                  <Link
                    to="/syllabus/cpu-scheduling"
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
          aim="To analyze and evaluate CPU scheduling algorithms by computing Completion Time (CT), Turnaround Time (TAT), Waiting Time (WT), and Response Time (RT) for a given workload."
          prerequisites={[
            "Process state transitions (Ready, Running, Terminated)",
            "Preemptive vs Non-Preemptive scheduling definitions",
            "Gantt Chart timeline construction",
          ]}
          algorithmDescription="The Short-Term Scheduler (CPU Scheduler) selects a process from the Ready Queue and allocates the CPU core using the Dispatcher. If the algorithm is preemptive, a newly arriving process with higher priority (or smaller burst) causes a context switch."
          pseudocode={`// CPU Scheduling Execution Loop
while (processes_remaining > 0) {
    if (ready_queue.isEmpty()) {
        cpu.idle();
        advance_time_to_next_arrival();
    } else {
        Process p = scheduler.select(ready_queue);
        Time slice = min(p.remaining_burst, quantum); // for RR
        p.execute(slice);
        if (p.is_finished()) {
            p.CT = current_time;
            p.TAT = p.CT - p.AT;
            p.WT = p.TAT - p.BT;
        } else {
            ready_queue.push(p);
        }
    }
}`}
          flowchartMermaid={CPU_FLOWCHART}
          formulas={[
            {
              name: "Turnaround Time (TAT)",
              formula: "TAT = Completion Time (CT) − Arrival Time (AT)",
              note: "Total elapsed time from submission to completion.",
            },
            {
              name: "Waiting Time (WT)",
              formula: "WT = Turnaround Time (TAT) − Burst Time (BT)",
              note: "Total time spent waiting in Ready Queue.",
            },
            {
              name: "Response Time (RT)",
              formula: "RT = Time of First Execution − Arrival Time (AT)",
              note: "Critical metric in interactive time-sharing systems.",
            },
            {
              name: "CPU Utilization",
              formula: "Utilization = (Total Busy Time / Total Schedule Span) × 100%",
            },
          ]}
          pitfalls={[
            "Do not assume all processes arrive at time 0 unless explicitly specified in the examination problem.",
            "In Round Robin, when a process's quantum expires at the EXACT same time as a new process arrives, convention dictates placing the newly arrived process into the Ready Queue BEFORE the preempted process.",
            "In non-preemptive SJF, if the CPU is running a job, it CANNOT be stopped even if a shorter job arrives.",
            "Watch out for CPU idle gaps in the Gantt chart when arrival times have gaps (e.g., P1 arrives at 0, P2 arrives at 5).",
          ]}
          complexity={{
            time: "O(n log n)",
            space: "O(n)",
            preemptive: algorithm === "round_robin" || algorithm === "srtf" || algorithm === "priority_preemptive",
          }}
        />
      )}

      {/* TAB 3: STEP-BY-STEP EXECUTION TRACE */}
      {activeTab === "steptrace" && result && (
        <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
          <div className="eyebrow">DISCRETE SIMULATION EXECUTION EVENT LOG ({result.events.length} Events)</div>
          <p className="small muted" style={{ margin: 0 }}>
            Every discrete scheduling event generated by the kernel simulation engine.
          </p>

          <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
              <thead>
                <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                  <th style={{ padding: "8px 12px" }}>Seq #</th>
                  <th style={{ padding: "8px 12px" }}>Time</th>
                  <th style={{ padding: "8px 12px" }}>Event Type</th>
                  <th style={{ padding: "8px 12px" }}>Entity</th>
                  <th style={{ padding: "8px 12px" }}>Event Description</th>
                </tr>
              </thead>
              <tbody>
                {result.events.map((ev, idx) => (
                  <tr
                    key={idx}
                    style={{
                      borderBottom: "1px solid var(--border)",
                      background: idx === currentEventIdx ? "#FFFBEB" : "transparent",
                    }}
                  >
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      #{ev.seq}
                    </td>
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)", fontWeight: 700 }}>
                      {ev.time ?? 0} ms
                    </td>
                    <td style={{ padding: "8px 12px" }}>
                      <span className="badge small" style={{ textTransform: "uppercase" }}>
                        {ev.type}
                      </span>
                    </td>
                    <td style={{ padding: "8px 12px", fontWeight: 700 }}>
                      {ev.entity_id ?? "SYSTEM"}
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
          title="CPU SCHEDULING VIVA & UNIVERSITY EXAM REVIEW QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
