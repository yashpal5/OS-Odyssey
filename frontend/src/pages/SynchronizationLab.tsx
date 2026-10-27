import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import type { SyncResult, SyncScenario, SyncScheduleMode } from "../lib/types";

const PRESETS = {
  lost_update: {
    label: "Lost Update Race (2 Threads, Preemptive)",
    scenario: "race_condition" as SyncScenario,
    threads: 2,
    iterations: 2,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 3,
    invertLocks: false,
  },
  cooperative_clean: {
    label: "Cooperative Execution (No Race, Clean)",
    scenario: "race_condition" as SyncScenario,
    threads: 2,
    iterations: 2,
    scheduleMode: "cooperative" as SyncScheduleMode,
    bufferSize: 3,
    invertLocks: false,
  },
  mutex_protected: {
    label: "Mutex Protected Counter (Mutual Exclusion)",
    scenario: "mutex_counter" as SyncScenario,
    threads: 3,
    iterations: 2,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 3,
    invertLocks: false,
  },
  bounded_buffer_normal: {
    label: "Producer-Consumer Bounded Buffer",
    scenario: "bounded_buffer" as SyncScenario,
    threads: 4,
    iterations: 2,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 2,
    invertLocks: false,
  },
  deadlock_inverted: {
    label: "Deadlock Pitfall (Inverted Mutex/Semaphore)",
    scenario: "bounded_buffer" as SyncScenario,
    threads: 2,
    iterations: 3,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 2,
    invertLocks: true,
  },
};

export const SynchronizationLab: React.FC = () => {
  const [scenario, setScenario] = useState<SyncScenario>("race_condition");
  const [threads, setThreads] = useState<number>(2);
  const [iterations, setIterations] = useState<number>(2);
  const [scheduleMode, setScheduleMode] = useState<SyncScheduleMode>("preemptive");
  const [bufferSize, setBufferSize] = useState<number>(3);
  const [invertLocks, setInvertLocks] = useState<boolean>(false);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<SyncResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const loadPreset = (key: keyof typeof PRESETS) => {
    const p = PRESETS[key];
    setScenario(p.scenario);
    setThreads(p.threads);
    setIterations(p.iterations);
    setScheduleMode(p.scheduleMode);
    setBufferSize(p.bufferSize);
    setInvertLocks(p.invertLocks);
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runSynchronization({
        scenario,
        threads,
        iterations,
        schedule_mode: scheduleMode,
        buffer_size: scenario === "bounded_buffer" ? bufferSize : undefined,
        invert_buffer_locks: invertLocks,
      });
      setResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  const getThreadBadgeColor = (tid: string) => {
    if (tid.startsWith("T1") || tid.startsWith("P1")) return "#2563EB";
    if (tid.startsWith("T2") || tid.startsWith("P2")) return "#EF6B3A";
    if (tid.startsWith("T3") || tid.startsWith("C1")) return "#10B981";
    if (tid.startsWith("C2")) return "#8B5CF6";
    return "#64748B";
  };

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "6px" }}>
        <div className="row">
          <Link to="/syllabus" className="small muted">
            ← Syllabus
          </Link>
          <span className="muted small">/</span>
          <span className="small muted">Unit 2 · Concurrency & Synchronization</span>
        </div>
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">LAB 06 · SYNCHRONIZATION</div>
            <h1 className="page-title">Concurrency & Synchronization Laboratory</h1>
          </div>
        </div>
        <p className="page-lead">
          Explore controlled discrete micro-step interleavings, atomicity violations (lost updates), mutex mutual exclusion,
          and semaphore bounded buffer producer-consumer dynamics.
        </p>
      </header>

      {/* Preset Selector */}
      <div className="card row" style={{ gap: "10px", alignItems: "center", flexWrap: "wrap" }}>
        <span className="small muted" style={{ fontWeight: 600 }}>
          Workload Presets:
        </span>
        {(Object.keys(PRESETS) as Array<keyof typeof PRESETS>).map((key) => (
          <button key={key} type="button" className="btn btn-sm" onClick={() => loadPreset(key)}>
            {PRESETS[key].label}
          </button>
        ))}
      </div>

      {/* Configuration Form */}
      <div className="card stack" style={{ gap: "16px" }}>
        <div className="row" style={{ gap: "16px", flexWrap: "wrap" }}>
          <div className="stack" style={{ gap: "4px", flex: 1, minWidth: "180px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Synchronization Scenario
            </label>
            <select
              className="select"
              value={scenario}
              onChange={(e) => setScenario(e.target.value as SyncScenario)}
            >
              <option value="race_condition">Race Condition (Lost Update)</option>
              <option value="mutex_counter">Mutex Protected Counter</option>
              <option value="bounded_buffer">Bounded Buffer (Producer/Consumer)</option>
            </select>
          </div>

          <div className="stack" style={{ gap: "4px", width: "120px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Thread Count
            </label>
            <input
              type="number"
              className="input"
              value={threads}
              min={2}
              max={6}
              onChange={(e) => setThreads(parseInt(e.target.value, 10) || 2)}
            />
          </div>

          <div className="stack" style={{ gap: "4px", width: "120px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Iterations / Thread
            </label>
            <input
              type="number"
              className="input"
              value={iterations}
              min={1}
              max={10}
              onChange={(e) => setIterations(parseInt(e.target.value, 10) || 1)}
            />
          </div>

          <div className="stack" style={{ gap: "4px", width: "160px" }}>
            <label className="small" style={{ fontWeight: 600 }}>
              Interleaving Discipline
            </label>
            <select
              className="select"
              value={scheduleMode}
              onChange={(e) => setScheduleMode(e.target.value as SyncScheduleMode)}
            >
              <option value="preemptive">Preemptive Interleaving</option>
              <option value="cooperative">Cooperative (Run-to-completion)</option>
            </select>
          </div>

          {scenario === "bounded_buffer" && (
            <div className="stack" style={{ gap: "4px", width: "120px" }}>
              <label className="small" style={{ fontWeight: 600 }}>
                Buffer Capacity
              </label>
              <input
                type="number"
                className="input"
                value={bufferSize}
                min={1}
                max={10}
                onChange={(e) => setBufferSize(parseInt(e.target.value, 10) || 3)}
              />
            </div>
          )}

          {scenario === "bounded_buffer" && (
            <div className="stack" style={{ gap: "4px", justifyContent: "center" }}>
              <label className="small row" style={{ gap: "6px", cursor: "pointer", marginTop: "18px" }}>
                <input
                  type="checkbox"
                  checked={invertLocks}
                  onChange={(e) => setInvertLocks(e.target.checked)}
                />
                <span>Invert Mutex/Empty Order</span>
              </label>
            </div>
          )}
        </div>

        <div className="row" style={{ justifyContent: "flex-end" }}>
          <button
            type="button"
            className="btn btn-primary"
            disabled={running}
            onClick={runSimulation}
          >
            {running ? "Simulating..." : "Simulate Interleavings"}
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
          {/* Diagnostic Status Alert */}
          {result.metrics.deadlock_detected && (
            <div className="alert alert-error">
              <strong>DEADLOCK DETECTED!</strong> All runnable threads are blocked waiting for semaphores/mutex locks.
              Check semaphore acquisition order.
            </div>
          )}
          {result.metrics.race_condition_occurred && (
            <div className="alert alert-warn" style={{ background: "#FEF2F2", borderColor: "#F87171" }}>
              <strong>RACE CONDITION OBSERVED!</strong> Non-atomic read-modify-write interleavings resulted in{" "}
              <strong>{result.metrics.lost_updates} lost update(s)</strong>. Final counter value is{" "}
              {result.metrics.actual_value} (expected: {result.metrics.expected_value}).
            </div>
          )}
          {!result.metrics.deadlock_detected && !result.metrics.race_condition_occurred && (
            <div className="alert" style={{ background: "#ECFDF5", borderColor: "#34D399", color: "#065F46" }}>
              <strong>SYNCHRONIZATION INVARIANTS UPHELD.</strong> Mutual exclusion and consistency preserved.
              Final value: {result.metrics.actual_value} (expected: {result.metrics.expected_value}).
            </div>
          )}

          {/* Metric Cards */}
          <div className="grid-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))" }}>
            <div className="card stat-card">
              <div className="stat-label">EXPECTED RESULT</div>
              <div className="stat-value">{result.metrics.expected_value}</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">ACTUAL RESULT</div>
              <div
                className="stat-value"
                style={{
                  color: result.metrics.actual_value === result.metrics.expected_value ? "#10B981" : "#EF4444",
                }}
              >
                {result.metrics.actual_value}
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">LOST UPDATES</div>
              <div
                className="stat-value"
                style={{ color: result.metrics.lost_updates > 0 ? "#EF4444" : "var(--ink)" }}
              >
                {result.metrics.lost_updates}
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">MICRO-STEPS EXECUTED</div>
              <div className="stat-value">{result.metrics.total_steps}</div>
            </div>
            <div className="card stat-card">
              <div className="stat-label">CONTEXT SWITCHES</div>
              <div className="stat-value">{result.metrics.context_switches}</div>
            </div>
          </div>

          {/* Thread States Overview */}
          <div className="card stack" style={{ gap: "12px" }}>
            <h3 className="section-title">Final Thread States & Register Contents</h3>
            <div className="row" style={{ gap: "12px", flexWrap: "wrap" }}>
              {Object.entries(result.final_state.threads).map(([tid, th]) => (
                <div
                  key={tid}
                  className="card"
                  style={{
                    flex: "1 1 200px",
                    background: "var(--bg)",
                    borderLeft: `4px solid ${getThreadBadgeColor(tid)}`,
                    padding: "12px",
                  }}
                >
                  <div className="row" style={{ justifyContent: "space-between", marginBottom: "6px" }}>
                    <span style={{ fontWeight: 700, color: getThreadBadgeColor(tid) }}>{tid}</span>
                    <span className="badge" style={{ fontSize: "11px" }}>{th.state}</span>
                  </div>
                  <div className="small muted">Role: {th.role}</div>
                  <div className="small muted">Completed: {th.completed_iterations} iter</div>
                  <div className="small muted">Register R: {th.local_reg}</div>
                  {th.blocked_on && (
                    <div className="small" style={{ color: "#EF4444", fontWeight: 600 }}>
                      Blocked on: {th.blocked_on}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Micro-Step Execution Timeline Table */}
          <div className="card stack" style={{ gap: "12px" }}>
            <h3 className="section-title">Discrete Micro-step Interleaving Trace</h3>
            <div style={{ maxHeight: "360px", overflowY: "auto" }}>
              <table className="table" style={{ width: "100%", textAlign: "left" }}>
                <thead>
                  <tr>
                    <th>Time</th>
                    <th>Thread</th>
                    <th>Micro-Op</th>
                    <th>Target</th>
                    <th>Local Reg</th>
                    <th>Counter / State</th>
                  </tr>
                </thead>
                <tbody>
                  {result.final_state.steps.map((st) => (
                    <tr key={st.time}>
                      <td><strong>t={st.time}</strong></td>
                      <td>
                        <span
                          className="badge"
                          style={{
                            background: getThreadBadgeColor(st.tid),
                            color: "#fff",
                            fontWeight: 700,
                          }}
                        >
                          {st.tid}
                        </span>
                      </td>
                      <td>
                        <code style={{ fontWeight: 700 }}>{st.op}</code>
                      </td>
                      <td>{st.target}</td>
                      <td>{st.local_reg !== undefined ? `R = ${st.local_reg}` : "—"}</td>
                      <td>
                        {st.counter !== undefined ? (
                          <span style={{ fontWeight: 600 }}>counter = {st.counter}</span>
                        ) : st.item !== undefined ? (
                          <span>item #{st.item}</span>
                        ) : (
                          "—"
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
