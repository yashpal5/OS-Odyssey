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
import type { DiskAlgorithm, DiskDirection, DiskResult } from "../lib/types";

const PRESETS = {
  textbook: {
    label: "Silberschatz Standard (Head 53, Queue: 98, 183, 37, 122...)",
    head: 53,
    queue: "98, 183, 37, 122, 14, 124, 65, 67",
    diskMin: 0,
    diskMax: 199,
    direction: "up" as DiskDirection,
  },
  boundary: {
    label: "Boundary Sweep Stress (Head 100, Queue: 10, 190, 20, 180...)",
    head: 100,
    queue: "10, 190, 20, 180, 5, 195",
    diskMin: 0,
    diskMax: 199,
    direction: "up" as DiskDirection,
  },
  downward: {
    label: "Downward Scan Test (Head 50, Queue: 12, 35, 78, 22, 95)",
    head: 50,
    queue: "12, 35, 78, 22, 95",
    diskMin: 0,
    diskMax: 100,
    direction: "down" as DiskDirection,
  },
};

const DISK_FLOWCHART = `flowchart TD
    Req["Incoming Track / Cylinder Requests"] --> AlgoCheck{"Select Disk Algorithm"}
    AlgoCheck -- FCFS --> FCFS_Path["Process in strict arrival order (No starvation, highest head seek)"]
    AlgoCheck -- SSTF --> SSTF_Path["Pick request with shortest seek distance from current head (Starvation hazard!)"]
    AlgoCheck -- SCAN / LOOK --> Scan_Path{"Direction: UP or DOWN?"}
    Scan_Path -->|SCAN| Scan_Boundary["Service requests in direction until physical disk boundary (0 or Max), then reverse"]
    Scan_Path -->|LOOK| Look_Reverse["Service requests in direction until last pending request, then reverse"]
    AlgoCheck -- C-SCAN / C-LOOK --> Circular_Path["Service requests in one direction only;<br/>wrap back to opposite end without servicing on return trip"]
`;

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "Why does Shortest Seek Time First (SSTF) pose a serious starvation hazard?",
    type: "conceptual" as const,
    modelAnswer:
      "SSTF continually dispatches the request closest to the current read/write head position. If a stream of requests arrives near the head, pending requests on distant tracks/cylinders may be postponed indefinitely (starvation).",
    keyTalkingPoints: [
      "Favors clustered requests in middle cylinders.",
      "Starves requests at peripheral disk extremes.",
    ],
  },
  {
    id: "q2",
    question: "Contrast SCAN with LOOK and C-SCAN with C-LOOK.",
    type: "viva" as const,
    modelAnswer:
      "SCAN and C-SCAN always travel all the way to the physical cylinder boundary (0 or Max) before reversing or wrapping. In contrast, LOOK and C-LOOK inspect pending requests and reverse/wrap immediately at the highest or lowest pending request, eliminating unnecessary head travel to disk ends.",
    keyTalkingPoints: [
      "SCAN touches 0 or 199 even if no requests are there.",
      "LOOK stops at highest/lowest request (e.g. 183 or 14).",
      "Circular (C-) variants provide more uniform wait times.",
    ],
  },
  {
    id: "q3",
    question: "What are the three components of secondary disk access latency?",
    type: "viva" as const,
    modelAnswer:
      "1. Seek Time: Moving the mechanical disk arm to the target cylinder/track.\n2. Rotational Latency: Waiting for the disk platter to spin the desired sector under the read/write head (Average = 0.5 / RPM).\n3. Transfer Time: Reading or writing the actual data bits from the sector.",
    keyTalkingPoints: [
      "Seek time is mechanically slowest (dominates access time).",
      "Total Access Time = Seek Time + Rotational Latency + Transfer Time.",
    ],
  },
  {
    id: "q4",
    question: "Why is C-SCAN often preferred over standard SCAN in heavy workloads?",
    type: "conceptual" as const,
    modelAnswer:
      "When the head reverses in standard SCAN, cylinders immediately behind the head were serviced most recently and have the fewest pending requests, while cylinders at the far end have waited the longest. C-SCAN treats cylinders as a circular list, always servicing in one direction to provide a uniform waiting time distribution.",
    keyTalkingPoints: [
      "Uniform response time across all tracks.",
      "Fast return trip without servicing requests.",
    ],
  },
];

export const DiskSchedulingLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("simulator");
  const [algorithm, setAlgorithm] = useState<DiskAlgorithm>("sstf");
  const [head, setHead] = useState<number>(53);
  const [queueInput, setQueueInput] = useState<string>(PRESETS.textbook.queue);
  const [diskMin, setDiskMin] = useState<number>(0);
  const [diskMax, setDiskMax] = useState<number>(199);
  const [direction, setDirection] = useState<DiskDirection>("up");
  const countWraparound = true;

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<DiskResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  // Playback state
  const [currentStepIdx, setCurrentStepIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [playbackSpeed, setPlaybackSpeed] = useState<number>(1); // 0.5x, 1x, 2x

  const loadPreset = (key: keyof typeof PRESETS) => {
    const p = PRESETS[key];
    setHead(p.head);
    setQueueInput(p.queue);
    setDiskMin(p.diskMin);
    setDiskMax(p.diskMax);
    setDirection(p.direction);
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    setIsPlaying(false);
    setCurrentStepIdx(0);
    try {
      const parsedQueue = queueInput
        .split(/[,\s]+/)
        .map((s) => parseInt(s.trim(), 10))
        .filter((n) => !isNaN(n));

      const res = await api.runDisk({
        algorithm,
        head,
        requests: parsedQueue,
        disk_min: diskMin,
        disk_max: diskMax,
        direction,
        count_wraparound: countWraparound,
      });
      setResult(res);
      setCurrentStepIdx(0);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  useEffect(() => {
    runSimulation();
  }, [algorithm, direction]);

  const path = result?.final_state?.path ?? [];
  const serviceSteps = result?.final_state?.service_steps ?? [];
  const isDirectional = ["scan", "c_scan", "look", "c_look"].includes(algorithm);

  // Playback timer
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | null = null;
    const delay = Math.round(700 / playbackSpeed);

    if (isPlaying && result && currentStepIdx < path.length - 1) {
      timer = setTimeout(() => {
        setCurrentStepIdx((prev) => prev + 1);
      }, delay);
    } else if (isPlaying && result && currentStepIdx >= path.length - 1) {
      setIsPlaying(false);
    }
    return () => {
      if (timer) clearTimeout(timer);
    };
  }, [isPlaying, currentStepIdx, result, playbackSpeed, path.length]);

  // SVG dimensions for trajectory graph
  const svgWidth = 640;
  const svgHeight = 280;
  const paddingX = 40;
  const paddingY = 40;

  const trackToX = (track: number) => {
    const range = Math.max(1, diskMax - diskMin);
    return paddingX + ((track - diskMin) / range) * (svgWidth - 2 * paddingX);
  };
  const stepToY = (stepIdx: number) => {
    const maxSteps = Math.max(1, path.length - 1);
    return paddingY + (stepIdx / maxSteps) * (svgHeight - 2 * paddingY);
  };

  const totalSteps = Math.max(0, path.length - 1);

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 05"
        category="SECONDARY STORAGE"
        title="Disk Scheduling Algorithm Workbench"
        description="Simulate disk head movement policies (FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK), plot head arm trajectories across cylinder tracks, and evaluate total seek counts."
        theoryLessonId="disk-scheduling"
        theoryLessonTitle="Disk Scheduling"
        learningObjectives={[
          "Total Head Movement & Seek Count Calculations",
          "Elevator Sweep: SCAN vs LOOK Boundary Differences",
          "Circular Policies: C-SCAN vs C-LOOK Return Trips",
          "Seek Time vs Rotational Latency vs Transfer Rate",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "simulator", label: "Arm Trajectory Workbench", icon: "💿" },
          { id: "theory", label: "Theory & Flowchart", icon: "📖" },
          { id: "steptrace", label: "Seek Step-by-Step Trace", icon: "🔍", badge: serviceSteps.length },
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

      {/* TAB 1: WORKBENCH & TRAJECTORY */}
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
            {/* Left 65%: Configuration and Trajectory SVG */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Algorithm Configuration Bar */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <div className="eyebrow">HEAD POSITION & CYLINDER QUEUE</div>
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

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1fr 120px 140px",
                    gap: "12px",
                  }}
                >
                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      DISK SCHEDULING ALGORITHM
                    </span>
                    <select
                      value={algorithm}
                      onChange={(e) => setAlgorithm(e.target.value as DiskAlgorithm)}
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
                      <option value="sstf">Shortest Seek Time First (SSTF)</option>
                      <option value="scan">SCAN (Elevator with boundary touch)</option>
                      <option value="c_scan">C-SCAN (Circular with boundary)</option>
                      <option value="look">LOOK (Elevator without boundary)</option>
                      <option value="c_look">C-LOOK (Circular without boundary)</option>
                    </select>
                  </label>

                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      INITIAL HEAD
                    </span>
                    <input
                      type="number"
                      min={diskMin}
                      max={diskMax}
                      value={head}
                      onChange={(e) => setHead(parseInt(e.target.value, 10) || 0)}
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

                  {isDirectional && (
                    <label className="stack" style={{ gap: "4px" }}>
                      <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                        ARM DIRECTION
                      </span>
                      <select
                        value={direction}
                        onChange={(e) => setDirection(e.target.value as DiskDirection)}
                        style={{
                          padding: "8px 10px",
                          borderRadius: "6px",
                          border: "1px solid var(--border)",
                          background: "var(--bg)",
                          fontWeight: 600,
                          fontSize: "13px",
                        }}
                      >
                        <option value="up">Towards High Cylinders (Up)</option>
                        <option value="down">Towards Low Cylinders (Down)</option>
                      </select>
                    </label>
                  )}
                </div>

                {/* Cylinder Request Queue Input */}
                <label className="stack" style={{ gap: "4px" }}>
                  <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                    CYLINDER REQUEST QUEUE (Separated by Commas or Spaces)
                  </span>
                  <input
                    type="text"
                    value={queueInput}
                    onChange={(e) => setQueueInput(e.target.value)}
                    placeholder="e.g. 98, 183, 37, 122, 14, 124, 65, 67"
                    style={{
                      padding: "8px 12px",
                      borderRadius: "6px",
                      border: "1px solid var(--border)",
                      background: "var(--bg)",
                      fontFamily: "var(--font-mono, monospace)",
                      fontSize: "13px",
                    }}
                  />
                </label>

                <div className="row" style={{ justifyContent: "flex-end" }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={running}
                    onClick={runSimulation}
                    style={{ padding: "8px 18px", fontWeight: 700 }}
                  >
                    {running ? "Simulating..." : "Simulate Head Movement ⚡"}
                  </button>
                </div>
              </div>

              {/* 2D Disk Head Trajectory Graph (SVG) */}
              {result && path.length > 0 && (
                <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <div className="eyebrow">HEAD ARM TRAJECTORY GRAPH</div>
                      <div className="small muted">
                        Horizontal axis represents cylinder tracks [{diskMin}..{diskMax}]. Vertical axis advances in time.
                      </div>
                    </div>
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
                      Head at: <strong style={{ color: "var(--accent)" }}>Cylinder {path[currentStepIdx]}</strong>
                    </div>
                  </div>

                  {/* Clean SVG Trajectory Visualizer */}
                  <div
                    style={{
                      background: "var(--bg)",
                      border: "1px solid var(--border)",
                      borderRadius: "6px",
                      padding: "10px",
                      overflowX: "auto",
                    }}
                  >
                    <svg
                      viewBox={`0 0 ${svgWidth} ${svgHeight}`}
                      style={{ width: "100%", height: "auto", display: "block" }}
                    >
                      {/* Grid Lines for Cylinders */}
                      {[diskMin, Math.round(diskMax * 0.25), Math.round(diskMax * 0.5), Math.round(diskMax * 0.75), diskMax].map(
                        (cyl, idx) => (
                          <g key={idx}>
                            <line
                              x1={trackToX(cyl)}
                              y1={paddingY - 10}
                              x2={trackToX(cyl)}
                              y2={svgHeight - paddingY + 10}
                              stroke="var(--border)"
                              strokeDasharray="3,3"
                            />
                            <text
                              x={trackToX(cyl)}
                              y={paddingY - 14}
                              textAnchor="middle"
                              fill="var(--muted)"
                              fontSize="11px"
                              fontFamily="var(--font-mono, monospace)"
                            >
                              {cyl}
                            </text>
                          </g>
                        )
                      )}

                      {/* Head Trajectory Polyline */}
                      {path.map((track, idx) => {
                        if (idx >= path.length - 1) return null;
                        const nextTrack = path[idx + 1];
                        const x1 = trackToX(track);
                        const y1 = stepToY(idx);
                        const x2 = trackToX(nextTrack);
                        const y2 = stepToY(idx + 1);
                        const isPast = idx < currentStepIdx;

                        return (
                          <line
                            key={idx}
                            x1={x1}
                            y1={y1}
                            x2={x2}
                            y2={y2}
                            stroke={isPast ? "var(--accent)" : "#CBD5E1"}
                            strokeWidth={isPast ? 3 : 2}
                            strokeDasharray={!isPast ? "4,4" : "none"}
                          />
                        );
                      })}

                      {/* Path Points / Markers */}
                      {path.map((track, idx) => {
                        const x = trackToX(track);
                        const y = stepToY(idx);
                        const isCurrent = idx === currentStepIdx;
                        const isStart = idx === 0;

                        return (
                          <g key={idx}>
                            <circle
                              cx={x}
                              cy={y}
                              r={isCurrent ? 7 : isStart ? 6 : 4}
                              fill={isCurrent ? "var(--accent)" : isStart ? "#3B82F6" : "#64748B"}
                              stroke="#FFFFFF"
                              strokeWidth={2}
                            />
                            <text
                              x={x}
                              y={y + (idx % 2 === 0 ? -10 : 16)}
                              textAnchor="middle"
                              fill="var(--ink)"
                              fontSize="10px"
                              fontWeight={isCurrent ? 800 : 600}
                              fontFamily="var(--font-mono, monospace)"
                            >
                              {track}
                            </text>
                          </g>
                        );
                      })}
                    </svg>
                  </div>

                  {/* Standardized Simulation Playback Toolbar */}
                  <SimulationToolbar
                    currentStep={currentStepIdx}
                    totalSteps={totalSteps}
                    isPlaying={isPlaying}
                    onPlayPause={() => setIsPlaying(!isPlaying)}
                    onFirst={() => setCurrentStepIdx(0)}
                    onPrev={() => setCurrentStepIdx((prev) => Math.max(0, prev - 1))}
                    onNext={() => setCurrentStepIdx((prev) => Math.min(totalSteps, prev + 1))}
                    onLast={() => setCurrentStepIdx(totalSteps)}
                    onReset={() => {
                      setIsPlaying(false);
                      setCurrentStepIdx(0);
                    }}
                    speed={playbackSpeed}
                    onSpeedChange={setPlaybackSpeed}
                    onSeek={(s) => setCurrentStepIdx(s)}
                  />
                </div>
              )}
            </div>

            {/* Right 35%: Performance Metrics & Step Diagnostics */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Summary Performance Metrics */}
              {result && (
                <MetricsGrid
                  title="Disk Head Performance"
                  columns="1fr 1fr"
                  metrics={[
                    {
                      label: "Total Head Seeks",
                      value: result.metrics.total_head_movement,
                      unit: "cylinders",
                      formula: "Σ |Track_{i+1} − Track_i|",
                      trend: result.metrics.total_head_movement < 300 ? "good" : "neutral",
                      highlight: true,
                    },
                    {
                      label: "Avg Seek Distance",
                      value: result.metrics.average_seek_distance,
                      unit: "cyl/req",
                      formula: "Total / Request Count",
                    },
                    {
                      label: "Requests Served",
                      value: result.metrics.request_count,
                      unit: "cylinders",
                    },
                    {
                      label: "Direction Changes",
                      value: result.metrics.direction_changes,
                      unit: "turns",
                    },
                  ]}
                />
              )}

              {/* Active Step Diagnostic Inspector */}
              <div className="card stack" style={{ gap: "10px", padding: "16px" }}>
                <div className="eyebrow" style={{ color: "var(--accent)" }}>
                  STEP INSPECTOR (STOP #{currentStepIdx})
                </div>

                <div className="stack" style={{ gap: "8px" }}>
                  <div
                    style={{
                      padding: "8px 12px",
                      borderRadius: "6px",
                      background: "var(--bg)",
                      border: "1px solid var(--border)",
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <span style={{ fontWeight: 700, fontSize: "13px" }}>
                      Current Cylinder: <strong>{path[currentStepIdx]}</strong>
                    </span>
                    <span className="badge" style={{ background: "var(--accent)", color: "#FFF", fontWeight: 800 }}>
                      STOP #{currentStepIdx}
                    </span>
                  </div>

                  {currentStepIdx > 0 && (
                    <div style={{ padding: "8px 10px", background: "var(--bg)", borderRadius: "4px", border: "1px solid var(--border)", fontSize: "12px" }}>
                      <div className="small muted">HEAD MOVEMENT FROM PREVIOUS STOP:</div>
                      <div style={{ fontWeight: 700, fontFamily: "var(--font-mono, monospace)", marginTop: "2px" }}>
                        |{path[currentStepIdx]} − {path[currentStepIdx - 1]}| ={" "}
                        <strong style={{ color: "var(--accent)" }}>
                          {Math.abs(path[currentStepIdx] - path[currentStepIdx - 1])} cylinders
                        </strong>
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Algorithm Profile Card */}
              <div className="card stack" style={{ gap: "8px", padding: "16px" }}>
                <div className="eyebrow">ALGORITHM PROFILE</div>
                <div style={{ fontSize: "14px", fontWeight: 700 }}>
                  {algorithm.toUpperCase()} Strategy
                </div>
                <p className="small muted" style={{ margin: 0, lineHeight: "1.5" }}>
                  {algorithm === "fcfs" && "Services requests in arrival order. Fair and free of starvation, but incurs largest mechanical head travel."}
                  {algorithm === "sstf" && "Selects request with minimum seek time from current position. Substantially cuts head movement; risks starving peripheral requests."}
                  {algorithm === "scan" && "Elevator algorithm. Sweeps towards disk boundary, servicing requests along the way, then reverses. Eliminates starvation."}
                  {algorithm === "c_scan" && "Circular SCAN. Sweeps in one direction, then immediately jumps back to start without servicing requests. Gives uniform wait times."}
                  {algorithm === "look" && "Variant of SCAN that reverses as soon as the last request in the current direction is reached, avoiding wasted boundary travel."}
                  {algorithm === "c_look" && "Variant of C-SCAN that only travels as far as the final request in each direction before wrapping directly to lowest request."}
                </p>
                <div style={{ marginTop: "6px" }}>
                  <Link
                    to="/syllabus/disk-scheduling"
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
          aim="To analyze and evaluate Disk Scheduling Algorithms (FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK) by calculating total mechanical head movements and average seek lengths."
          prerequisites={[
            "Disk geometry (Platters, Tracks, Cylinders, Sectors)",
            "Seek time vs Rotational latency vs Data transfer rate",
            "Starvation in SSTF and elevator solutions",
          ]}
          algorithmDescription="Operating systems utilize disk scheduling to optimize mechanical head travel across hard disk platters. By servicing requests in a strategic geometrical order rather than arrival sequence, average seek time is minimized."
          pseudocode={`// SSTF Disk Scheduling
while (pending_requests.length > 0) {
    closest = find_minimum_seek(current_head, pending_requests);
    total_movement += abs(closest - current_head);
    current_head = closest;
    pending_requests.remove(closest);
}`}
          flowchartMermaid={DISK_FLOWCHART}
          formulas={[
            {
              name: "Total Head Movement",
              formula: "Total Seek = Σ |Track_{i+1} − Track_i|",
              note: "Sum of absolute distances between consecutive stops in path.",
            },
            {
              name: "Average Seek Distance",
              formula: "Avg Seek = Total Head Movement / Total Serviced Requests",
            },
            {
              name: "Average Rotational Latency",
              formula: "Latency = 0.5 × (60 / RPM) seconds",
              note: "Average time for disk platter to make half a revolution.",
            },
          ]}
          pitfalls={[
            "In SCAN vs LOOK: SCAN goes all the way to 0 or 199 even if no request exists at the end. LOOK stops at the furthest pending request.",
            "In C-SCAN vs C-LOOK: C-SCAN wraps between the absolute ends (199 -> 0). C-LOOK wraps between the outermost requests (e.g. 183 -> 14).",
            "Remember that seek count is always an absolute positive distance (|a - b|).",
          ]}
          complexity={{
            time: "O(n log n)",
            space: "O(n)",
            preemptive: false,
          }}
        />
      )}

      {/* TAB 3: STEP-BY-STEP EXECUTION TRACE */}
      {activeTab === "steptrace" && result && (
        <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
          <div className="eyebrow">HEAD MOVEMENT STOP LOG ({serviceSteps.length} Stops)</div>
          <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
              <thead>
                <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                  <th style={{ padding: "8px 12px" }}>Stop #</th>
                  <th style={{ padding: "8px 12px" }}>From Cylinder</th>
                  <th style={{ padding: "8px 12px" }}>To Cylinder</th>
                  <th style={{ padding: "8px 12px" }}>Seek Distance</th>
                  <th style={{ padding: "8px 12px" }}>Cumulative Seek</th>
                </tr>
              </thead>
              <tbody>
                {serviceSteps.map((st, idx) => (
                  <tr
                    key={idx}
                    style={{
                      borderBottom: "1px solid var(--border)",
                      background: idx === currentStepIdx ? "#FFFBEB" : "transparent",
                    }}
                  >
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      #{st.step}
                    </td>
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      Cylinder {st.from}
                    </td>
                    <td style={{ padding: "8px 12px", fontWeight: 700, fontFamily: "var(--font-mono, monospace)" }}>
                      Cylinder {st.track}
                    </td>
                    <td style={{ padding: "8px 12px", color: "var(--accent)", fontWeight: 700, fontFamily: "var(--font-mono, monospace)" }}>
                      {st.distance} cyl
                    </td>
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      Stop #{st.step}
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
          title="DISK SCHEDULING VIVA & UNIVERSITY EXAM REVIEW QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
