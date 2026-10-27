import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import type { LinuxExperimentDescriptor, LinuxRunResult } from "../lib/types";

export const LinuxLab: React.FC = () => {
  const [experiments, setExperiments] = useState<LinuxExperimentDescriptor[]>([]);
  const [selectedId, setSelectedId] = useState<string>("process_tree");
  const [processLimit, setProcessLimit] = useState<number>(10);
  const [memUnit, setMemUnit] = useState<string>("MB");

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<LinuxRunResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    api
      .getLinuxExperiments()
      .then((data) => {
        setExperiments(data);
        if (data.length > 0) setSelectedId(data[0].id);
      })
      .catch((err) => setError(err instanceof ApiError ? err : new ApiError(0, "INIT_ERROR", String(err))));
  }, []);

  const runSelected = async () => {
    setLoading(true);
    setError(null);
    try {
      const params: Record<string, unknown> = {};
      if (selectedId === "process_tree") params.limit = processLimit;
      if (selectedId === "memory_stats") params.unit = memUnit;

      const res = await api.runLinuxExperiment(selectedId, params);
      setResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "RUN_ERROR", String(e)));
    } finally {
      setLoading(false);
    }
  };

  const currentExp = experiments.find((e) => e.id === selectedId);

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "6px" }}>
        <div className="row">
          <Link to="/syllabus" className="small muted">
            ← Syllabus
          </Link>
          <span className="muted small">/</span>
          <span className="small muted">Systems & Architecture</span>
        </div>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">LAB 07 · LINUX ADAPTER</div>
            <h1 className="page-title">Safe Linux Experimentation Laboratory</h1>
          </div>
        </div>
        <p className="page-lead">
          Execute bounded, allowlisted OS kernel introspection commands. Examine process trees, file descriptor tables,
          CPU architecture, and virtual memory statistics safely without free-form shell exposure.
        </p>
      </header>

      {/* Security Banner */}
      <div className="card" style={{ background: "#EFF6FF", borderColor: "#BFDBFE", padding: "14px 18px" }}>
        <div className="row" style={{ gap: "10px", alignItems: "center" }}>
          <span style={{ fontSize: "18px" }}>🛡️</span>
          <span className="small" style={{ color: "#1E40AF", lineHeight: "1.5" }}>
            <strong>Sandboxed & Allowlisted:</strong> To ensure deterministic safety and prevent host tampering,
            OS Odyssey strictly forbids arbitrary shell string evaluation. Each probe maps to a validated,
            bounded system introspection adapter.
          </span>
        </div>
      </div>

      {/* Experiment Picker Cards */}
      <div className="grid-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))" }}>
        {experiments.map((exp) => (
          <button
            key={exp.id}
            type="button"
            className={`card ${selectedId === exp.id ? "active-experiment" : ""}`}
            style={{
              textAlign: "left",
              cursor: "pointer",
              border: selectedId === exp.id ? "2px solid var(--accent)" : "1px solid var(--border)",
              background: selectedId === exp.id ? "var(--card)" : "var(--bg)",
              padding: "16px",
            }}
            onClick={() => {
              setSelectedId(exp.id);
              setResult(null);
            }}
          >
            <div className="eyebrow" style={{ fontSize: "10px", marginBottom: "4px" }}>
              {exp.category}
            </div>
            <div style={{ fontWeight: 700, fontSize: "15px", marginBottom: "6px" }}>
              {exp.name}
            </div>
            <code style={{ fontSize: "11px", color: "var(--accent)", display: "block", marginBottom: "8px" }}>
              {exp.command_mimicked}
            </code>
            <p className="small muted" style={{ margin: 0 }}>
              {exp.description}
            </p>
          </button>
        ))}
      </div>

      {/* Parameter Inputs & Run Button */}
      {currentExp && (
        <div className="card row" style={{ gap: "20px", alignItems: "flex-end", flexWrap: "wrap" }}>
          {selectedId === "process_tree" && (
            <div className="stack" style={{ gap: "4px", width: "160px" }}>
              <label className="small" style={{ fontWeight: 600 }}>
                Process Count Limit
              </label>
              <input
                type="number"
                className="input"
                min={1}
                max={25}
                value={processLimit}
                onChange={(e) => setProcessLimit(parseInt(e.target.value, 10) || 10)}
              />
            </div>
          )}

          {selectedId === "memory_stats" && (
            <div className="stack" style={{ gap: "4px", width: "160px" }}>
              <label className="small" style={{ fontWeight: 600 }}>
                Display Unit
              </label>
              <select
                className="select"
                value={memUnit}
                onChange={(e) => setMemUnit(e.target.value)}
              >
                <option value="KB">Kilobytes (KB)</option>
                <option value="MB">Megabytes (MB)</option>
                <option value="GB">Gigabytes (GB)</option>
              </select>
            </div>
          )}

          <button
            type="button"
            className="btn btn-primary"
            disabled={loading}
            onClick={runSelected}
          >
            {loading ? "Probing System..." : `Execute: ${currentExp.command_mimicked}`}
          </button>
        </div>
      )}

      {error && (
        <div className="alert alert-error">
          <strong>Error [{error.code}]:</strong> {error.message}
        </div>
      )}

      {/* Terminal Output Display */}
      {result && (
        <div className="stack" style={{ gap: "16px" }}>
          <div className="card stack" style={{ background: "#111318", color: "#F3F0E8", padding: "18px", gap: "12px", border: "1px solid #2D3139" }}>
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #2D3139", paddingBottom: "8px" }}>
              <div className="row" style={{ gap: "8px", alignItems: "center" }}>
                <span style={{ display: "inline-block", width: "10px", height: "10px", borderRadius: "50%", background: "#EF4444" }} />
                <span style={{ display: "inline-block", width: "10px", height: "10px", borderRadius: "50%", background: "#F59E0B" }} />
                <span style={{ display: "inline-block", width: "10px", height: "10px", borderRadius: "50%", background: "#10B981" }} />
                <span style={{ fontFamily: "monospace", fontSize: "12px", color: "#9CA3AF", marginLeft: "6px" }}>
                  student@os-odyssey:~$ {result.command_name} {result.args.join(" ")}
                </span>
              </div>
              <div style={{ fontFamily: "monospace", fontSize: "11px", color: "#6B7280" }}>
                elapsed: {result.execution_time_ms}ms · exit: 0
              </div>
            </div>

            <pre
              style={{
                margin: 0,
                fontFamily: "monospace",
                fontSize: "13px",
                lineHeight: "1.5",
                whiteSpace: "pre-wrap",
                color: "#E5E7EB",
                maxHeight: "380px",
                overflowY: "auto",
              }}
            >
              {result.stdout}
            </pre>
          </div>

          {/* Parsed JSON Inspection Toggle */}
          <details className="card" style={{ padding: "12px 16px" }}>
            <summary style={{ cursor: "pointer", fontWeight: 600, fontSize: "13px" }}>
              Inspect Structured Kernel Metadata (JSON Object)
            </summary>
            <pre style={{ margin: "10px 0 0", fontSize: "12px", background: "var(--bg)", padding: "12px", borderRadius: "6px", overflowX: "auto" }}>
              {JSON.stringify(result.parsed_data, null, 2)}
            </pre>
          </details>
        </div>
      )}
    </div>
  );
};
