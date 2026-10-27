import React from "react";
import { Link } from "react-router-dom";
import { useAsync } from "../lib/hooks";
import { api } from "../lib/api";

export const Dashboard: React.FC = () => {
  const { data: syllabus } = useAsync(() => api.syllabus(), []);
  const { data: recent } = useAsync(() => api.recentRuns(5), []);

  return (
    <div className="stack" style={{ gap: "32px" }}>
      <header className="stack" style={{ gap: "12px" }}>
        <div className="eyebrow">
          OS Odyssey <span className="accent">·</span> Interactive Systems Lab
        </div>
        <h1 className="display">
          Understand the system <span className="accent-text">beneath</span> every program.
        </h1>
        <p className="lede">
          Explore the complete four-unit Operating Systems syllabus through verifiable execution:
          inspect Gantt schedules, observe deterministic state transitions, compare resource algorithms,
          and prepare with worked numerical examples.
        </p>

        <div className="row" style={{ marginTop: "12px" }}>
          <Link to="/labs/cpu-scheduling" className="btn btn-accent">
            Launch CPU Lab
          </Link>
          <Link to="/syllabus" className="btn">
            Explore Syllabus
          </Link>
          <Link to="/compare" className="btn btn-ghost">
            Compare Algorithms →
          </Link>
        </div>
      </header>

      {/* Stats summary */}
      <section className="grid grid-4" aria-label="Coverage stats">
        <div className="panel">
          <div className="eyebrow">Total Topics</div>
          <div style={{ fontSize: "36px", fontWeight: "800", marginTop: "4px" }}>
            {syllabus?.coverage.topics ?? 42}
          </div>
          <div className="muted small">100% syllabus representation</div>
        </div>

        <div className="panel">
          <div className="eyebrow">Core Deep Labs</div>
          <div style={{ fontSize: "36px", fontWeight: "800", marginTop: "4px", color: "var(--orange-ink)" }}>
            {syllabus?.coverage.interactive_lab ?? 6}
          </div>
          <div className="muted small">Simulators with event traces</div>
        </div>

        <div className="panel">
          <div className="eyebrow">Guided Topics</div>
          <div style={{ fontSize: "36px", fontWeight: "800", marginTop: "4px", color: "var(--blue)" }}>
            {syllabus?.coverage.guided ?? 36}
          </div>
          <div className="muted small">Structured conceptual lessons</div>
        </div>

        <div className="panel">
          <div className="eyebrow">Syllabus Units</div>
          <div style={{ fontSize: "36px", fontWeight: "800", marginTop: "4px" }}>4</div>
          <div className="muted small">Units 1 through 4 covered</div>
        </div>
      </section>

      {/* Units overview */}
      <section className="stack">
        <div className="panel-head">
          <div>
            <h2 className="panel-title">Four-Unit Learning Syllabus</h2>
            <div className="panel-sub">Select a unit or topic to view objectives, key concepts, and practical models.</div>
          </div>
          <Link to="/syllabus" className="small" style={{ fontWeight: 600 }}>
            View full syllabus →
          </Link>
        </div>

        <div className="grid grid-2">
          {syllabus?.units.map((unit) => (
            <div key={unit.id} className="panel" style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
              <div className="row" style={{ justifyContent: "space-between" }}>
                <span className="chip">Unit {unit.number}</span>
                <span className="small muted">{unit.coverage.topics} topics ({unit.coverage.interactive_lab} labs)</span>
              </div>
              <h3 style={{ fontSize: "19px", fontWeight: 750 }}>{unit.title}</h3>
              <p className="small muted" style={{ flex: 1 }}>{unit.summary}</p>
              <div className="row" style={{ gap: "6px", marginTop: "auto" }}>
                <Link to={`/syllabus?unit=${unit.number}`} className="btn btn-sm">
                  Explore Unit {unit.number}
                </Link>
                {unit.number === 1 && (
                  <Link to="/labs/cpu-scheduling" className="btn btn-sm btn-ghost" style={{ color: "var(--orange-ink)" }}>
                    CPU Lab →
                  </Link>
                )}
                {unit.number === 2 && (
                  <>
                    <Link to="/labs/synchronization" className="btn btn-sm btn-ghost" style={{ color: "var(--orange-ink)" }}>
                      Sync Lab →
                    </Link>
                    <Link to="/labs/deadlock" className="btn btn-sm btn-ghost">
                      Deadlock →
                    </Link>
                  </>
                )}
                {unit.number === 3 && (
                  <>
                    <Link to="/labs/disk" className="btn btn-sm btn-ghost" style={{ color: "var(--orange-ink)" }}>
                      Disk Lab →
                    </Link>
                    <Link to="/labs/page-replacement" className="btn btn-sm btn-ghost">
                      Paging →
                    </Link>
                  </>
                )}
                {unit.number === 4 && (
                  <>
                    <Link to="/labs/linux" className="btn btn-sm btn-ghost" style={{ color: "var(--orange-ink)" }}>
                      Linux Lab →
                    </Link>
                    <Link to="/practice" className="btn btn-sm btn-ghost">
                      Exam Practice →
                    </Link>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Recent Activity */}
      {recent && recent.runs.length > 0 && (
        <section className="panel">
          <div className="panel-head">
            <div>
              <h2 className="panel-title">Recent Simulation Runs</h2>
              <div className="panel-sub">Saved traces and execution evidence from this session</div>
            </div>
          </div>
          <div className="table-wrap">
            <table className="data">
              <thead>
                <tr>
                  <th>Run ID</th>
                  <th>Module</th>
                  <th>Algorithm</th>
                  <th>Status</th>
                  <th>Latency</th>
                  <th>Source</th>
                  <th>Export</th>
                </tr>
              </thead>
              <tbody>
                {recent.runs.map((r) => (
                  <tr key={r.run_id}>
                    <td className="mono">{r.run_id}</td>
                    <td>{r.module}</td>
                    <td><strong>{r.algorithm}</strong></td>
                    <td><span className="chip chip-ok chip-dot" /> {r.status}</td>
                    <td className="num">{r.elapsed_ms.toFixed(1)} ms</td>
                    <td><span className="chip">{r.source}</span></td>
                    <td>
                      <a href={api.exportUrl(r.run_id, "json")} download className="btn btn-sm btn-ghost">
                        JSON
                      </a>
                      <a href={api.exportUrl(r.run_id, "csv")} download className="btn btn-sm btn-ghost">
                        CSV
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
};
