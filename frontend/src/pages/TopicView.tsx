import React from "react";
import { Link, useParams } from "react-router-dom";
import { useAsync } from "../lib/hooks";
import { api } from "../lib/api";
import { MarkdownLesson } from "../components/MarkdownLesson";

export const TopicView: React.FC = () => {
  const { topicId } = useParams<{ topicId: string }>();
  const { data: topic, loading, error } = useAsync(() => api.topic(topicId || ""), [topicId]);

  if (loading) {
    return <div className="skeleton" style={{ minHeight: "350px" }} />;
  }

  if (error || !topic) {
    return (
      <div className="alert alert-err">
        <div>
          <strong>Error loading topic:</strong> {error?.message ?? "Topic not found."}
        </div>
        <Link to="/syllabus" className="btn btn-sm" style={{ marginLeft: "auto" }}>
          Back to Syllabus
        </Link>
      </div>
    );
  }

  return (
    <div className="stack" style={{ gap: "28px" }}>
      <header className="stack" style={{ gap: "8px" }}>
        <div className="row">
          <Link to="/syllabus" className="small muted">
            ← Back to Syllabus
          </Link>
          <span className="muted small">/</span>
          <span className="small muted">{topic.unit_title}</span>
        </div>

        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start", marginTop: "8px" }}>
          <div>
            <div className="eyebrow">UNIT {topic.unit.toString().padStart(2, "0")} · LESSON</div>
            <h1 className="page-title">{topic.title}</h1>
          </div>
          <div className="row">
            <span className={`chip ${topic.coverage === "interactive_lab" ? "chip-lab" : "chip-guided"}`}>
              {topic.coverage === "interactive_lab" ? "Interactive Lab Available" : "Conceptual Topic"}
            </span>
            {topic.lab && topic.lab.status === "available" && (
              <Link to={topic.lab.route} className="btn btn-accent btn-sm">
                Launch Interactive Lab
              </Link>
            )}
          </div>
        </div>

        <p className="lede">{topic.summary}</p>
      </header>

      {/* Objectives & Key points */}
      <div className="grid grid-2">
        <section className="panel">
          <h2 className="panel-title" style={{ marginBottom: "14px" }}>Learning Objectives</h2>
          <ul style={{ margin: 0, paddingLeft: "20px", display: "flex", flexDirection: "column", gap: "8px" }}>
            {topic.objectives.map((obj, i) => (
              <li key={i} className="small">{obj}</li>
            ))}
          </ul>
        </section>

        <section className="panel">
          <h2 className="panel-title" style={{ marginBottom: "14px" }}>Key Conceptual Insights</h2>
          <ul style={{ margin: 0, paddingLeft: "20px", display: "flex", flexDirection: "column", gap: "8px" }}>
            {topic.key_points.map((pt, i) => (
              <li key={i} className="small" style={{ color: "var(--ink)" }}>{pt}</li>
            ))}
          </ul>
        </section>
      </div>

      {/* Comprehensive Syllabus Lesson Content & Diagrams */}
      {topic.lesson_markdown && (
        <section className="panel stack" style={{ gap: "16px", padding: "28px" }}>
          <MarkdownLesson content={topic.lesson_markdown} />
        </section>
      )}

      {/* Lab Banner if present */}
      {topic.lab && (
        <section className="panel" style={{ background: "var(--paper-2)", border: "1px solid var(--orange-soft)" }}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <div>
              <div className="eyebrow" style={{ color: "var(--orange-ink)" }}>PRACTICAL WORKBENCH</div>
              <h2 className="panel-title" style={{ marginTop: "4px" }}>{topic.lab.title}</h2>
              <p className="small muted" style={{ marginTop: "4px" }}>{topic.lab.summary}</p>
            </div>
            {topic.lab.status === "available" ? (
              <Link to={topic.lab.route} className="btn btn-accent">
                Open Simulation Lab →
              </Link>
            ) : (
              <span className="chip chip-muted">Coming in {topic.lab.milestone}</span>
            )}
          </div>
        </section>
      )}

      {/* Related Topics */}
      {topic.related.length > 0 && (
        <section className="panel">
          <h2 className="panel-title" style={{ marginBottom: "12px" }}>Related Syllabus Topics</h2>
          <div className="row" style={{ gap: "10px" }}>
            {topic.related.map((r) => (
              <Link key={r.id} to={`/syllabus/${r.id}`} className="btn btn-sm">
                {r.title} →
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};
