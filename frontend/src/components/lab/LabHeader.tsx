import React from "react";
import { Link } from "react-router-dom";

export interface LabHeaderProps {
  labNumber: string; // e.g. "LAB 01"
  category: string; // e.g. "PROCESS SCHEDULING"
  title: string; // e.g. "CPU Scheduling Algorithm Workbench"
  description: string;
  theoryLessonId: string; // e.g. "cpu-scheduling"
  theoryLessonTitle?: string;
  learningObjectives?: string[];
  statusBadge?: string;
}

export const LabHeader: React.FC<LabHeaderProps> = ({
  labNumber,
  category,
  title,
  description,
  theoryLessonId,
  theoryLessonTitle,
  learningObjectives,
  statusBadge,
}) => {
  return (
    <header className="stack" style={{ gap: "12px", marginBottom: "8px" }}>
      {/* Breadcrumbs */}
      <div className="row" style={{ gap: "8px", alignItems: "center" }}>
        <Link to="/laboratories" className="small muted" style={{ textDecoration: "none" }}>
          ← Virtual Laboratories
        </Link>
        <span className="muted small">/</span>
        <span className="small muted" style={{ textTransform: "uppercase", letterSpacing: "0.05em" }}>
          {category}
        </span>
        <span className="muted small">/</span>
        <span className="small" style={{ fontWeight: 600 }}>
          {labNumber}
        </span>
      </div>

      {/* Main Title Row */}
      <div
        className="row"
        style={{
          justifyContent: "space-between",
          alignItems: "flex-start",
          flexWrap: "wrap",
          gap: "16px",
        }}
      >
        <div style={{ flex: "1 1 500px" }}>
          <div className="row" style={{ gap: "8px", alignItems: "center", marginBottom: "4px" }}>
            <span
              style={{
                fontFamily: "var(--font-mono, monospace)",
                fontSize: "12px",
                fontWeight: 800,
                color: "var(--accent, #EF6B3A)",
                letterSpacing: "0.08em",
                textTransform: "uppercase",
              }}
            >
              {labNumber} · {category}
            </span>
            {statusBadge && (
              <span className="badge small" style={{ background: "#E0F2FE", color: "#0369A1", fontWeight: 700 }}>
                {statusBadge}
              </span>
            )}
          </div>
          <h1
            style={{
              fontSize: "28px",
              fontWeight: 800,
              letterSpacing: "-0.02em",
              margin: "0 0 6px 0",
              color: "var(--ink, #111318)",
            }}
          >
            {title}
          </h1>
          <p
            style={{
              fontSize: "15px",
              lineHeight: "1.6",
              color: "var(--muted, #555)",
              margin: 0,
              maxWidth: "760px",
            }}
          >
            {description}
          </p>
        </div>

        {/* Link to Theory Lesson */}
        <div style={{ alignSelf: "center" }}>
          <Link
            to={`/syllabus/${theoryLessonId}`}
            className="btn btn-secondary"
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "8px",
              fontSize: "13px",
              fontWeight: 600,
              padding: "8px 14px",
              borderRadius: "6px",
              border: "1px solid var(--border)",
              background: "var(--card)",
              textDecoration: "none",
            }}
          >
            <span>📖</span>
            <span>
              Theory Lesson: <strong>{theoryLessonTitle || theoryLessonId}</strong> →
            </span>
          </Link>
        </div>
      </div>

      {/* Learning Objectives Quick Pill Strip */}
      {learningObjectives && learningObjectives.length > 0 && (
        <div
          className="row"
          style={{
            gap: "8px",
            flexWrap: "wrap",
            paddingTop: "4px",
          }}
        >
          <span className="small muted" style={{ fontWeight: 600, alignSelf: "center", marginRight: "4px" }}>
            KEY OUTCOMES:
          </span>
          {learningObjectives.map((obj, i) => (
            <span
              key={i}
              className="badge"
              style={{
                fontSize: "11px",
                background: "var(--bg)",
                border: "1px solid var(--border)",
                color: "var(--ink)",
                padding: "3px 8px",
              }}
            >
              ✓ {obj}
            </span>
          ))}
        </div>
      )}
    </header>
  );
};
