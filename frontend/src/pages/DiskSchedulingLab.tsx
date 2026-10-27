import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import type { DiskAlgorithm, DiskDirection, DiskResult } from "../lib/types";

const PRESETS = {
  textbook: {
    label: "Silberschatz Textbook (Head 53, Queue: 98, 183, 37, 122, 14, 124, 65, 67)",
    head: 53,
    queue: "98, 183, 37, 122, 14, 124, 65, 67",
    diskMin: 0,
    diskMax: 199,
    direction: "up" as DiskDirection,
  },
  boundary: {
    label: "Boundary Sweep Stress (Head 100, Queue: 10, 190, 20, 180, 5, 195)",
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

export const DiskSchedulingLab: React.FC = () => {
  const [algorithm, setAlgorithm] = useState<DiskAlgorithm>("sstf");
  const [head, setHead] = useState<number>(53);
  const [queueInput, setQueueInput] = useState<string>(PRESETS.textbook.queue);
  const [diskMin, setDiskMin] = useState<number>(0);
  const [diskMax, setDiskMax] = useState<number>(199);
  const [direction, setDirection] = useState<DiskDirection>("up");
  const [countWraparound, setCountWraparound] = useState<boolean>(true);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<DiskResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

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
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  const isDirectional = ["scan", "c_scan", "look", "c_look"].includes(algorithm);

  // SVG dimensions for trajectory graph
  const svgWidth = 720;
  const svgHeight = 320;
  const paddingX = 40;
  const paddingY = 40;

  const path = result?.final_state?.path ?? [];
  const trackToX = (track: number) => {
    const range = Math.max(1, diskMax - diskMin);
    return paddingX + ((track - diskMin) / range) * (svgWidth - 2 * paddingX);
  };
  const stepToY = (stepIdx: number) => {
    const maxSteps = Math.max(1, path.length - 1);
    return paddingY + (stepIdx / maxSteps) * (svgHeight - 2 * paddingY);
  };

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "6px" }}>
        <div className="row">
          <Link to="/syllabus" className="small muted">
            ← Syllabus
          </Link>
          <span className="muted small">/</span>
          <span className="small muted">Unit 3 · Storage Management</span>
        </div>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">LAB 05 · DISK SCHEDULING</div>
            <h1 className="page-title">Disk Scheduling Laboratory</h1>
          </div>
          <div className="row">
            <Link to="/compare" className="btn btn-sm">
              Comparison Workbench →
            </Link>
          </div>
        </div>
        <p className="page-lead">
          Simulate rotary head seek trajectories, directional elevators, and cylindrical boundary handling across
          FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK.
        </p>
      </header>

      {/* Preset Selector */}
      <div className="card row" style={{ gap: "10px", alignItems: "center", flexWrap: "wrap" }}>
        <span className="small muted" style={{ fontWeight: 600 }}>
          Load Workload Preset:
        </span>
        {(Object.keys(PRESETS) as Array<keyof typeof PRESETS>).map((key) => (
          <button key={key} type="button" className="btn btn-sm" onClick={() => loadPreset(key)}>
            {PRESETS[key].label}
          </button>
        ))}
      </div>

      {/* Controls Form */}
      <div className="card stack" style={{ gap: "16px" }}>
        <div className="row" style={{ gap: "16px", flexWrap: "wrap" }}>
          <div className="stack" style={{ gap: "4px", flex: 1, minWidth: "160px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Algorithm
            </label>
            <select
              className="select"
              value={algorithm}
              onChange={(e) => setAlgorithm(e.target.value as DiskAlgorithm)}
            >
              <option value="fcfs">FCFS (First-Come, First-Served)</option>
              <option value="sstf">SSTF (Shortest Seek Time First)</option>
              <option value="scan">SCAN (Elevator)</option>
              <option value="c_scan">C-SCAN (Circular SCAN)</option>
              <option value="look">LOOK</option>
              <option value="c_look">C-LOOK (Circular LOOK)</option>
            </select>
          </div>

          <div className="stack" style={{ gap: "4px", width: "110px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Initial Head
            </label>
            <input
              type="number"
              className="input"
              value={head}
              min={diskMin}
              max={diskMax}
              onChange={(e) => setHead(parseInt(e.target.value, 10) || 0)}
            />
          </div>

          <div className="stack" style={{ gap: "4px", width: "100px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Disk Min
            </label>
            <input
              type="number"
              className="input"
              value={diskMin}
              min={0}
              onChange={(e) => setDiskMin(parseInt(e.target.value, 10) || 0)}
            />
          </div>

          <div className="stack" style={{ gap: "4px", width: "100px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Disk Max
            </label>
            <input
              type="number"
              className="input"
              value={diskMax}
              min={diskMin + 1}
              onChange={(e) => setDiskMax(parseInt(e.target.value, 10) || 199)}
            />
          </div>

          {isDirectional && (
            <div className="stack" style={{ gap: "4px", width: "120px" }}>
              <label className="small" style={{ fontWeight: 600 }}>
                Initial Direction
              </label>
              <select
                className="select"
                value={direction}
                onChange={(e) => setDirection(e.target.value as DiskDirection)}
              >
                <option value="up">Up (→ Max)</option>
                <option value="down">Down (← 0)</option>
              </select>
            </div>
          )}

          {["c_scan", "c_look"].includes(algorithm) && (
            <div className="stack" style={{ gap: "4px", justifyContent: "center" }}>
              <label className="small row" style={{ gap: "6px", cursor: "pointer", marginTop: "18px" }}>
                <input
                  type="checkbox"
                  checked={countWraparound}
                  onChange={(e) => setCountWraparound(e.target.checked)}
                />
                <span>Count Return Jump</span>
              </label>
            </div>
          )}
        </div>

        <div className="stack" style={{ gap: "4px" }}>
          <label className="small" style={{ fontWeight: 600 }}>
            Request Queue (Cylinder indices separated by comma or space)
          </label>
          <input
            type="text"
            className="input"
            value={queueInput}
            onChange={(e) => setQueueInput(e.target.value)}
            placeholder="e.g. 98, 183, 37, 122, 14, 124, 65, 67"
          />
        </div>

        <div className="row" style={{ justifyContent: "flex-end", marginTop: "4px" }}>
          <button
            type="button"
            className="btn btn-primary"
            disabled={running}
            onClick={runSimulation}
          >
            {running ? "Simulating..." : "Run Disk Simulation"}
          </button>
        </div>

        {error && (
          <div className="alert alert-error">
            <strong>Error [{error.code}]:</strong> {error.message}
          </div>
        )}
      </div>

      {/* Results Section */}
      {result && (
        <div className="stack" style={{ gap: "24px" }}>
          {/* Summary Metric Cards */}
          <div className="grid-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))" }}>
            <div className="card stat-card">
              <div className="stat-label">TOTAL HEAD MOVEMENT</div>
              <div className="stat-value" style={{ color: "var(--accent)" }}>
                {result.metrics.total_head_movement} <span className="small muted">cyl</span>
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">AVG SEEK DISTANCE</div>
              <div className="stat-value">
                {result.metrics.average_seek_distance.toFixed(1)} <span className="small muted">cyl/req</span>
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">REQUESTS SERVICED</div>
              <div className="stat-value">{result.metrics.request_count}</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">DIRECTION REVERSALS</div>
              <div className="stat-value">{result.metrics.direction_changes}</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">CIRCULAR JUMPS</div>
              <div className="stat-value">{result.metrics.wraparounds}</div>
            </div>
          </div>

          {/* Visual Head Trajectory Graph */}
          <div className="card stack" style={{ gap: "12px" }}>
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
              <h3 className="section-title">Head Trajectory (Seek Trace)</h3>
              <div className="row small muted" style={{ gap: "16px" }}>
                <span>● Initial Head: <strong>{result.input_summary.head as number}</strong></span>
                <span>Track Range: <strong>{diskMin} .. {diskMax}</strong></span>
              </div>
            </div>

            <div style={{ overflowX: "auto", background: "var(--bg)", borderRadius: "8px", padding: "12px" }}>
              <svg
                width={svgWidth}
                height={svgHeight}
                viewBox={`0 0 ${svgWidth} ${svgHeight}`}
                style={{ display: "block", margin: "0 auto", overflow: "visible" }}
              >
                {/* Cylinder Track Grid Lines */}
                {[0, 0.25, 0.5, 0.75, 1].map((pct, i) => {
                  const trackVal = Math.round(diskMin + pct * (diskMax - diskMin));
                  const x = trackToX(trackVal);
                  return (
                    <g key={i}>
                      <line
                        x1={x}
                        y1={paddingY - 10}
                        x2={x}
                        y2={svgHeight - paddingY + 10}
                        stroke="var(--border)"
                        strokeDasharray="4 4"
                      />
                      <text
                        x={x}
                        y={paddingY - 16}
                        fill="var(--muted)"
                        fontSize="11"
                        textAnchor="middle"
                        fontFamily="monospace"
                      >
                        {trackVal}
                      </text>
                    </g>
                  );
                })}

                {/* Trajectory Polyline */}
                {path.map((track, i) => {
                  if (i === 0) return null;
                  const prevTrack = path[i - 1];
                  const x1 = trackToX(prevTrack);
                  const y1 = stepToY(i - 1);
                  const x2 = trackToX(track);
                  const y2 = stepToY(i);
                  const isJump = Math.abs(track - prevTrack) > (diskMax - diskMin) * 0.7 && ["c_scan", "c_look"].includes(algorithm);
                  return (
                    <line
                      key={i}
                      x1={x1}
                      y1={y1}
                      x2={x2}
                      y2={y2}
                      stroke={isJump ? "var(--muted)" : "var(--accent)"}
                      strokeWidth={isJump ? "1.5" : "2.5"}
                      strokeDasharray={isJump ? "3 3" : undefined}
                    />
                  );
                })}

                {/* Head Trajectory Dots */}
                {path.map((track, i) => {
                  const x = trackToX(track);
                  const y = stepToY(i);
                  const isStart = i === 0;
                  const isEnd = i === path.length - 1;
                  return (
                    <g key={i}>
                      <circle
                        cx={x}
                        cy={y}
                        r={isStart ? 6 : 4.5}
                        fill={isStart ? "#2563EB" : isEnd ? "#10B981" : "var(--accent)"}
                        stroke="#fff"
                        strokeWidth="1.5"
                      />
                      <text
                        x={x + (x > svgWidth - 60 ? -8 : 8)}
                        y={y + 4}
                        fill="var(--ink)"
                        fontSize="11"
                        fontWeight="600"
                        fontFamily="monospace"
                        textAnchor={x > svgWidth - 60 ? "end" : "start"}
                      >
                        {track}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>
          </div>

          {/* Step By Step Service Table */}
          <div className="card stack" style={{ gap: "12px" }}>
            <h3 className="section-title">Step-by-Step Head Movements</h3>
            <div style={{ overflowX: "auto" }}>
              <table className="table" style={{ width: "100%", textAlign: "left" }}>
                <thead>
                  <tr>
                    <th>Step</th>
                    <th>From Track</th>
                    <th>To Track</th>
                    <th>Seek Distance</th>
                    <th>Cumulative Movement</th>
                  </tr>
                </thead>
                <tbody>
                  {(() => {
                    let cum = 0;
                    return result.final_state.service_steps.map((st) => {
                      cum += st.distance;
                      return (
                        <tr key={st.step}>
                          <td><strong>#{st.step}</strong></td>
                          <td>Track {st.from}</td>
                          <td>
                            <span style={{ fontWeight: 600, color: "var(--accent)" }}>
                              Track {st.track}
                            </span>
                          </td>
                          <td>{st.distance} tracks</td>
                          <td>{cum} tracks</td>
                        </tr>
                      );
                    });
                  })()}
                </tbody>
              </table>
            </div>
          </div>

          {/* Educational Notes */}
          <div className="card stack" style={{ gap: "8px" }}>
            <h4 style={{ margin: 0, fontSize: "14px", fontWeight: 700 }}>Conventions & Invariant Guarantees</h4>
            <ul style={{ margin: 0, paddingLeft: "20px", color: "var(--muted)", fontSize: "13px", lineHeight: "1.6" }}>
              {result.notes.map((note, idx) => (
                <li key={idx}>{note}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};
