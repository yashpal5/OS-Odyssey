import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import { pct } from "../lib/format";
import type { PageAlgorithm, PageReplacementResult } from "../lib/types";

const PRESETS = {
  textbook: {
    label: "Silberschatz Textbook (7,0,1,2,0,3,0,4,2,3,0,3,2,1,2,0,1,7,0,1)",
    frameCount: 3,
    referenceString: "7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1",
  },
  belady: {
    label: "Belady's Anomaly Test (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5)",
    frameCount: 3,
    referenceString: "1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5",
  },
  short: {
    label: "Short Reference (1, 2, 3, 1, 4)",
    frameCount: 3,
    referenceString: "1, 2, 3, 1, 4",
  },
};

export const PageReplacementLab: React.FC = () => {
  const [algorithm, setAlgorithm] = useState<PageAlgorithm>("fifo");
  const [frameCount, setFrameCount] = useState<number>(3);
  const [refInput, setRefInput] = useState<string>(PRESETS.textbook.referenceString);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<PageReplacementResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const loadPreset = (key: keyof typeof PRESETS) => {
    setFrameCount(PRESETS[key].frameCount);
    setRefInput(PRESETS[key].referenceString);
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    try {
      const parsedRefs = refInput
        .split(/[,\s]+/)
        .map((s) => s.trim())
        .filter((s) => s.length > 0);

      const res = await api.runPageReplacement({
        algorithm,
        frame_count: frameCount,
        reference_string: parsedRefs,
      });
      setResult(res);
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
          <span className="small muted">Unit 3</span>
        </div>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">LAB 03 · VIRTUAL MEMORY</div>
            <h1 className="page-title">Page Replacement Laboratory</h1>
          </div>
          <div className="row">
            <Link to="/compare" className="btn btn-sm">
              Open in Comparison Workbench →
            </Link>
          </div>
        </div>
        <p className="lede">
          Simulate FIFO, LRU, and Optimal page replacement policies. Inspect frame occupancy at each reference,
          track page hits versus faults, observe victim eviction decisions, and evaluate Belady's anomaly.
        </p>
      </header>

      {/* 2-Column Workbench */}
      <div className="grid grid-2" style={{ gridTemplateColumns: "360px 1fr", alignItems: "start" }}>
        {/* Left Column: Config */}
        <div className="stack" style={{ gap: "18px" }}>
          <div className="panel">
            <div className="panel-head">
              <h2 className="panel-title">Workload Presets</h2>
            </div>
            <div className="field">
              <label htmlFor="preset-select">Standard Benchmark Cases:</label>
              <select
                id="preset-select"
                className="select"
                onChange={(e) => loadPreset(e.target.value as keyof typeof PRESETS)}
                defaultValue="textbook"
              >
                {Object.entries(PRESETS).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="panel stack" style={{ gap: "14px" }}>
            <div className="panel-head">
              <h2 className="panel-title">Parameters</h2>
            </div>

            <div className="field">
              <label htmlFor="algo-select">Replacement Algorithm:</label>
              <select
                id="algo-select"
                className="select"
                value={algorithm}
                onChange={(e) => setAlgorithm(e.target.value as PageAlgorithm)}
              >
                <option value="fifo">First-In, First-Out (FIFO)</option>
                <option value="lru">Least Recently Used (LRU)</option>
                <option value="optimal">Optimal (Theoretical MIN)</option>
              </select>
            </div>

            <div className="field">
              <label htmlFor="frame-input">Number of Frames (M):</label>
              <input
                id="frame-input"
                type="number"
                min={1}
                max={20}
                className="input"
                value={frameCount}
                onChange={(e) => setFrameCount(parseInt(e.target.value, 10) || 1)}
              />
            </div>

            <div className="field">
              <label htmlFor="ref-input">Page Reference String (comma or space separated):</label>
              <textarea
                id="ref-input"
                className="input"
                rows={4}
                style={{ resize: "vertical", fontFamily: "var(--mono)", fontSize: "13px" }}
                value={refInput}
                onChange={(e) => setRefInput(e.target.value)}
              />
            </div>

            <button
              className="btn btn-accent"
              style={{ width: "100%", padding: "11px", marginTop: "8px" }}
              onClick={runSimulation}
              disabled={running}
            >
              {running ? "Simulating..." : "▶ Run Page Replacement"}
            </button>
          </div>
        </div>

        {/* Right Column: Results & Visualization */}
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
              <h3>Paging Simulator Ready</h3>
              <p className="small muted">
                Click <strong>Run Page Replacement</strong> to observe page fault hits, evictions, and frame states.
              </p>
            </div>
          )}

          {result && (
            <>
              {/* Metrics Strip */}
              <div className="grid grid-3">
                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Page Faults</div>
                  <div style={{ fontSize: "28px", fontWeight: "800", color: "var(--red)" }}>
                    {result.metrics.page_faults} / {result.metrics.reference_count}
                  </div>
                  <div className="muted small">
                    Fault rate: {pct(result.metrics.fault_rate)}
                  </div>
                </div>

                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Page Hits</div>
                  <div style={{ fontSize: "28px", fontWeight: "800", color: "var(--green)" }}>
                    {result.metrics.page_hits} / {result.metrics.reference_count}
                  </div>
                  <div className="muted small">
                    Hit rate: {pct(result.metrics.hit_rate)}
                  </div>
                </div>

                <div className="panel" style={{ padding: "14px 18px" }}>
                  <div className="eyebrow">Frames Allocated</div>
                  <div style={{ fontSize: "28px", fontWeight: "800" }}>
                    {result.metrics.frame_count} <span className="small muted">slots</span>
                  </div>
                  <div className="muted small">
                    Final resident: [{result.metrics.final_frames.join(", ")}]
                  </div>
                </div>
              </div>

              {/* Step-by-Step Frame Matrix */}
              <div className="panel">
                <div className="panel-head">
                  <div>
                    <h2 className="panel-title">Frame Transition Matrix</h2>
                    <div className="panel-sub">
                      Step-by-step memory frame state over the execution sequence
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

                <div className="table-wrap">
                  <table className="data" style={{ textAlign: "center" }}>
                    <thead>
                      <tr>
                        <th style={{ textAlign: "left" }}>Step</th>
                        <th>Ref Page</th>
                        <th>Result</th>
                        <th>Evicted Victim</th>
                        <th>Resident Frames</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.final_state.steps.map((st) => (
                        <tr key={st.step}>
                          <td style={{ textAlign: "left" }} className="mono muted">
                            t={st.step}
                          </td>
                          <td>
                            <strong>{st.page}</strong>
                          </td>
                          <td>
                            <span className={`chip ${st.status === "HIT" ? "chip-ok" : "chip-err"}`}>
                              {st.status}
                            </span>
                          </td>
                          <td className="muted">{st.victim ? st.victim : "-"}</td>
                          <td>
                            <div className="row" style={{ justifyContent: "center", gap: "4px" }}>
                              {st.frames.map((f, fIdx) => (
                                <span
                                  key={fIdx}
                                  className="chip"
                                  style={{
                                    border: f === st.page ? "1px solid var(--orange)" : "1px solid var(--line)",
                                    background: f === st.page ? "var(--orange-soft)" : "var(--paper-2)",
                                    fontWeight: f === st.page ? 750 : 500,
                                  }}
                                >
                                  {f}
                                </span>
                              ))}
                            </div>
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
