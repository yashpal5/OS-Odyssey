import React, { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useAsync } from "../lib/hooks";
import { api } from "../lib/api";
import type { TopicSummary } from "../lib/types";

export const SyllabusExplorer: React.FC = () => {
  const [params, setParams] = useSearchParams();
  const unitFilter = params.get("unit") ? parseInt(params.get("unit")!, 10) : null;
  const [search, setSearch] = useState("");
  const { data: syllabus, loading } = useAsync(() => api.syllabus(), []);

  if (loading || !syllabus) {
    return <div className="skeleton" style={{ minHeight: "400px" }} />;
  }

  const filteredUnits = syllabus.units.filter((u) => unitFilter === null || u.number === unitFilter);

  const filterTopic = (t: TopicSummary) => {
    if (!search.trim()) return true;
    const q = search.toLowerCase();
    return t.title.toLowerCase().includes(q) || t.summary.toLowerCase().includes(q);
  };

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "8px" }}>
        <div className="eyebrow">
          Syllabus Index <span className="accent">·</span> 4 Units Covered
        </div>
        <h1 className="page-title">Operating Systems Syllabus Explorer</h1>
        <p className="lede">
          Review core foundational concepts and launch deep simulation labs mapped directly to textbook curriculum.
        </p>

        {/* Filters */}
        <div className="row" style={{ marginTop: "12px", gap: "8px" }}>
          <button
            className={`btn btn-sm ${unitFilter === null ? "btn-primary" : ""}`}
            onClick={() => setParams({})}
          >
            All Units ({syllabus.coverage.topics})
          </button>
          {syllabus.units.map((u) => (
            <button
              key={u.id}
              className={`btn btn-sm ${unitFilter === u.number ? "btn-primary" : ""}`}
              onClick={() => setParams({ unit: u.number.toString() })}
            >
              Unit {u.number} ({u.coverage.topics})
            </button>
          ))}
          <div className="spacer" />
          <input
            type="search"
            className="input"
            style={{ maxWidth: "260px", padding: "6px 12px", fontSize: "13px" }}
            placeholder="Search topics..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </header>

      {/* Units & Topics */}
      <div className="stack" style={{ gap: "24px" }}>
        {filteredUnits.map((u) => {
          const matchedTopics = u.topics.filter(filterTopic);
          if (matchedTopics.length === 0) return null;

          return (
            <section key={u.id} className="panel">
              <div className="panel-head">
                <div>
                  <div className="eyebrow">UNIT {u.number.toString().padStart(2, "0")}</div>
                  <h2 className="panel-title" style={{ fontSize: "20px", marginTop: "2px" }}>
                    {u.title}
                  </h2>
                  <div className="panel-sub" style={{ marginTop: "4px" }}>{u.summary}</div>
                </div>
                <span className="chip">
                  {matchedTopics.length} {matchedTopics.length === 1 ? "topic" : "topics"}
                </span>
              </div>

              <div className="grid grid-2" style={{ marginTop: "16px" }}>
                {matchedTopics.map((t) => (
                  <div
                    key={t.id}
                    className="panel"
                    style={{
                      background: "var(--paper-2)",
                      border: "1px solid var(--line-soft)",
                      padding: "16px",
                      display: "flex",
                      flexDirection: "column",
                      gap: "10px",
                    }}
                  >
                    <div className="row" style={{ justifyContent: "space-between" }}>
                      <span className={`chip ${t.coverage === "interactive_lab" ? "chip-lab" : "chip-guided"}`}>
                        {t.coverage === "interactive_lab" ? "Deep Lab" : "Guided Lesson"}
                      </span>
                    </div>

                    <h3 style={{ fontSize: "16px", fontWeight: 700 }}>
                      <Link to={`/syllabus/${t.id}`}>{t.title}</Link>
                    </h3>

                    <p className="small muted" style={{ flex: 1 }}>{t.summary}</p>

                    <div className="row" style={{ marginTop: "auto", paddingTop: "8px", gap: "8px" }}>
                      <Link to={`/syllabus/${t.id}`} className="btn btn-sm btn-ghost">
                        Study Details →
                      </Link>
                      {t.lab_id && (
                        <Link
                          to={
                            t.lab_id === "disk-scheduling"
                              ? "/labs/disk"
                              : `/labs/${t.lab_id}`
                          }
                          className="btn btn-sm btn-accent"
                        >
                          Open Simulator
                        </Link>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
};
