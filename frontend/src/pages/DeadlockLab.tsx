import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import type { DeadlockDetectionResult, DeadlockSafetyResult } from "../lib/types";

const BANKER_PRESET = {
  process_ids: ["P0", "P1", "P2", "P3", "P4"],
  resource_types: ["A", "B", "C"],
  available: [3, 3, 2],
  allocation: [
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2],
  ],
  maximum: [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3],
  ],
};

const DETECTION_PRESET = {
  process_ids: ["P0", "P1", "P2"],
  resource_types: ["A", "B"],
  available: [0, 0],
  allocation: [
    [0, 1],
    [1, 0],
    [0, 1],
  ],
  request: [
    [1, 0],
    [0, 1],
    [1, 0],
  ],
};

export const DeadlockLab: React.FC = () => {
  const [mode, setMode] = useState<"safety" | "detection">("safety");

  // State for Banker's
  const [bankerPids] = useState<string[]>(BANKER_PRESET.process_ids);
  const [bankerRtypes] = useState<string[]>(BANKER_PRESET.resource_types);
  const [bankerAvail, setBankerAvail] = useState<number[]>(BANKER_PRESET.available);
  const [bankerAlloc, setBankerAlloc] = useState<number[][]>(BANKER_PRESET.allocation);
  const [bankerMax, setBankerMax] = useState<number[][]>(BANKER_PRESET.maximum);

  // State for Detection
  const [detectPids] = useState<string[]>(DETECTION_PRESET.process_ids);
  const [detectRtypes] = useState<string[]>(DETECTION_PRESET.resource_types);
  const [detectAvail, setDetectAvail] = useState<number[]>(DETECTION_PRESET.available);
  const [detectAlloc, setDetectAlloc] = useState<number[][]>(DETECTION_PRESET.allocation);
  const [detectReq, setDetectReq] = useState<number[][]>(DETECTION_PRESET.request);

  const [running, setRunning] = useState(false);
  const [safetyResult, setSafetyResult] = useState<DeadlockSafetyResult | null>(null);
  const [detectResult, setDetectResult] = useState<DeadlockDetectionResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const runBankers = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runDeadlockSafety({
        process_ids: bankerPids,
        resource_types: bankerRtypes,
        available: bankerAvail,
        allocation: bankerAlloc,
        maximum: bankerMax,
      });
      setSafetyResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  const runDetection = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runDeadlockDetection({
        process_ids: detectPids,
        resource_types: detectRtypes,
        available: detectAvail,
        allocation: detectAlloc,
        request: detectReq,
      });
      setDetectResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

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
            <div className="eyebrow">LAB 04 · DEADLOCK MANAGEMENT</div>
            <h1 className="page-title">Deadlock Laboratory (Banker's & Detection)</h1>
          </div>
          <div className="row" style={{ gap: "6px" }}>
            <button
              className={`btn btn-sm ${mode === "safety" ? "btn-primary" : "btn-ghost"}`}
              onClick={() => {
                setMode("safety");
                setError(null);
              }}
            >
              Banker's Safety (Avoidance)
            </button>
            <button
              className={`btn btn-sm ${mode === "detection" ? "btn-primary" : "btn-ghost"}`}
              onClick={() => {
                setMode("detection");
                setError(null);
              }}
            >
              Deadlock Detection
            </button>
          </div>
        </div>
        <p className="lede">
          {mode === "safety"
            ? "Calculate Need = Max - Allocation, trace step-by-step Work vector accumulation, and determine if a safe execution sequence exists."
            : "Evaluate system resource deadlock based on current Allocation, Outstanding Requests, and Available vectors."}
        </p>
      </header>

      {error && (
        <div className="alert alert-err">
          <div>
            <strong>Error [{error.code}]:</strong> {error.message}
          </div>
        </div>
      )}

      {mode === "safety" ? (
        /* Banker's Safety View */
        <div className="grid grid-2" style={{ gridTemplateColumns: "1fr 1fr", alignItems: "start" }}>
          <div className="stack" style={{ gap: "18px" }}>
            <div className="panel">
              <div className="panel-head">
                <h2 className="panel-title">Available Resources Vector</h2>
              </div>
              <div className="row" style={{ gap: "10px" }}>
                {bankerRtypes.map((r, idx) => (
                  <div key={r} className="field">
                    <label>{r}:</label>
                    <input
                      type="number"
                      min={0}
                      className="input"
                      style={{ width: "70px" }}
                      value={bankerAvail[idx]}
                      onChange={(e) => {
                        const next = [...bankerAvail];
                        next[idx] = parseInt(e.target.value, 10) || 0;
                        setBankerAvail(next);
                      }}
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="panel">
              <div className="panel-head">
                <h2 className="panel-title">Allocation & Maximum Matrices</h2>
              </div>
              <div className="table-wrap">
                <table className="data">
                  <thead>
                    <tr>
                      <th>PID</th>
                      {bankerRtypes.map((r) => (
                        <th key={`alloc-${r}`} className="num">
                          Alloc {r}
                        </th>
                      ))}
                      {bankerRtypes.map((r) => (
                        <th key={`max-${r}`} className="num">
                          Max {r}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {bankerPids.map((pid, pIdx) => (
                      <tr key={pid}>
                        <td>
                          <strong>{pid}</strong>
                        </td>
                        {bankerRtypes.map((_, rIdx) => (
                          <td key={`alloc-${pIdx}-${rIdx}`} className="num">
                            <input
                              type="number"
                              min={0}
                              className="input"
                              style={{ width: "50px", padding: "3px" }}
                              value={bankerAlloc[pIdx][rIdx]}
                              onChange={(e) => {
                                const next = bankerAlloc.map((row) => [...row]);
                                next[pIdx][rIdx] = parseInt(e.target.value, 10) || 0;
                                setBankerAlloc(next);
                              }}
                            />
                          </td>
                        ))}
                        {bankerRtypes.map((_, rIdx) => (
                          <td key={`max-${pIdx}-${rIdx}`} className="num">
                            <input
                              type="number"
                              min={0}
                              className="input"
                              style={{ width: "50px", padding: "3px" }}
                              value={bankerMax[pIdx][rIdx]}
                              onChange={(e) => {
                                const next = bankerMax.map((row) => [...row]);
                                next[pIdx][rIdx] = parseInt(e.target.value, 10) || 0;
                                setBankerMax(next);
                              }}
                            />
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <button
                className="btn btn-accent"
                style={{ width: "100%", padding: "11px", marginTop: "18px" }}
                onClick={runBankers}
                disabled={running}
              >
                {running ? "Checking..." : "▶ Run Banker's Safety Algorithm"}
              </button>
            </div>
          </div>

          {/* Results Side */}
          <div className="stack" style={{ gap: "18px" }}>
            {!safetyResult && (
              <div className="panel empty">
                <h3>Banker's Algorithm Ready</h3>
                <p className="small muted">
                  Click <strong>Run Banker's Safety Algorithm</strong> to evaluate safe sequences and need matrices.
                </p>
              </div>
            )}

            {safetyResult && (
              <>
                <div
                  className="panel"
                  style={{
                    borderLeft: safetyResult.metrics.is_safe
                      ? "6px solid var(--green)"
                      : "6px solid var(--red)",
                  }}
                >
                  <div className="eyebrow">Evaluation Result</div>
                  <h2
                    className="panel-title"
                    style={{
                      fontSize: "24px",
                      color: safetyResult.metrics.is_safe ? "var(--green)" : "var(--red)",
                    }}
                  >
                    {safetyResult.metrics.is_safe ? "✓ SYSTEM IS IN A SAFE STATE" : "✗ UNSAFE STATE DETECTED"}
                  </h2>
                  {safetyResult.metrics.is_safe ? (
                    <div style={{ marginTop: "10px" }}>
                      <strong>Safe Sequence: </strong>
                      <span className="mono" style={{ fontSize: "16px", color: "var(--orange-ink)" }}>
                        &lt;{safetyResult.metrics.safe_sequence.join(" → ")}&gt;
                      </span>
                    </div>
                  ) : (
                    <div className="small muted" style={{ marginTop: "8px" }}>
                      No safe sequence exists. Unfinished processes: [
                      {safetyResult.metrics.unfinished_processes.join(", ")}].
                    </div>
                  )}
                </div>

                {/* Step Trace */}
                <div className="panel">
                  <div className="panel-head">
                    <h2 className="panel-title">Safety Execution Trace</h2>
                  </div>
                  <div className="table-wrap">
                    <table className="data">
                      <thead>
                        <tr>
                          <th>Step</th>
                          <th>PID</th>
                          <th>Need</th>
                          <th>Work (Before)</th>
                          <th>Alloc Released</th>
                          <th>Work (After)</th>
                        </tr>
                      </thead>
                      <tbody>
                        {safetyResult.final_state.step_trace.map((tr) => (
                          <tr key={tr.step}>
                            <td>{tr.step}</td>
                            <td>
                              <strong>{tr.pid}</strong>
                            </td>
                            <td className="mono">[{tr.need?.join(", ")}]</td>
                            <td className="mono">[{tr.work_before.join(", ")}]</td>
                            <td className="mono">[{tr.allocation.join(", ")}]</td>
                            <td className="mono">
                              <strong>[{tr.work_after.join(", ")}]</strong>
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
      ) : (
        /* Deadlock Detection View */
        <div className="grid grid-2" style={{ gridTemplateColumns: "1fr 1fr", alignItems: "start" }}>
          <div className="stack" style={{ gap: "18px" }}>
            <div className="panel">
              <div className="panel-head">
                <h2 className="panel-title">Available Resources</h2>
              </div>
              <div className="row" style={{ gap: "10px" }}>
                {detectRtypes.map((r, idx) => (
                  <div key={r} className="field">
                    <label>{r}:</label>
                    <input
                      type="number"
                      min={0}
                      className="input"
                      style={{ width: "70px" }}
                      value={detectAvail[idx]}
                      onChange={(e) => {
                        const next = [...detectAvail];
                        next[idx] = parseInt(e.target.value, 10) || 0;
                        setDetectAvail(next);
                      }}
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="panel">
              <div className="panel-head">
                <h2 className="panel-title">Current Allocation & Outstanding Request Matrices</h2>
              </div>
              <div className="table-wrap">
                <table className="data">
                  <thead>
                    <tr>
                      <th>PID</th>
                      {detectRtypes.map((r) => (
                        <th key={`d-alloc-${r}`} className="num">
                          Alloc {r}
                        </th>
                      ))}
                      {detectRtypes.map((r) => (
                        <th key={`d-req-${r}`} className="num">
                          Request {r}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {detectPids.map((pid, pIdx) => (
                      <tr key={pid}>
                        <td>
                          <strong>{pid}</strong>
                        </td>
                        {detectRtypes.map((_, rIdx) => (
                          <td key={`d-alloc-${pIdx}-${rIdx}`} className="num">
                            <input
                              type="number"
                              min={0}
                              className="input"
                              style={{ width: "50px", padding: "3px" }}
                              value={detectAlloc[pIdx][rIdx]}
                              onChange={(e) => {
                                const next = detectAlloc.map((row) => [...row]);
                                next[pIdx][rIdx] = parseInt(e.target.value, 10) || 0;
                                setDetectAlloc(next);
                              }}
                            />
                          </td>
                        ))}
                        {detectRtypes.map((_, rIdx) => (
                          <td key={`d-req-${pIdx}-${rIdx}`} className="num">
                            <input
                              type="number"
                              min={0}
                              className="input"
                              style={{ width: "50px", padding: "3px" }}
                              value={detectReq[pIdx][rIdx]}
                              onChange={(e) => {
                                const next = detectReq.map((row) => [...row]);
                                next[pIdx][rIdx] = parseInt(e.target.value, 10) || 0;
                                setDetectReq(next);
                              }}
                            />
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <button
                className="btn btn-accent"
                style={{ width: "100%", padding: "11px", marginTop: "18px" }}
                onClick={runDetection}
                disabled={running}
              >
                {running ? "Analyzing..." : "▶ Run Deadlock Detection"}
              </button>
            </div>
          </div>

          {/* Results Side */}
          <div className="stack" style={{ gap: "18px" }}>
            {!detectResult && (
              <div className="panel empty">
                <h3>Detection Algorithm Ready</h3>
                <p className="small muted">
                  Click <strong>Run Deadlock Detection</strong> to analyze outstanding requests against available capacity.
                </p>
              </div>
            )}

            {detectResult && (
              <div
                className="panel"
                style={{
                  borderLeft: detectResult.metrics.is_deadlocked
                    ? "6px solid var(--red)"
                    : "6px solid var(--green)",
                }}
              >
                <div className="eyebrow">Detection Outcome</div>
                <h2
                  className="panel-title"
                  style={{
                    fontSize: "24px",
                    color: detectResult.metrics.is_deadlocked ? "var(--red)" : "var(--green)",
                  }}
                >
                  {detectResult.metrics.is_deadlocked
                    ? "⚠ DEADLOCK DETECTED"
                    : "✓ NO DEADLOCK DETECTED"}
                </h2>
                {detectResult.metrics.is_deadlocked ? (
                  <div style={{ marginTop: "10px" }}>
                    <strong>Deadlocked Processes: </strong>
                    <span className="chip chip-err">
                      [{detectResult.metrics.deadlocked_processes.join(", ")}]
                    </span>
                  </div>
                ) : (
                  <div className="small muted" style={{ marginTop: "8px" }}>
                    All processes can successfully complete their requested resource allocations.
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
