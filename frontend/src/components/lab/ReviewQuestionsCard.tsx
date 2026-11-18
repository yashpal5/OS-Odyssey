import React, { useState } from "react";

export interface ReviewQuestionItem {
  id: string;
  question: string;
  type: "viva" | "numerical" | "conceptual";
  modelAnswer: string;
  keyTalkingPoints?: string[];
}

export interface ReviewQuestionsCardProps {
  title?: string;
  questions: ReviewQuestionItem[];
}

export const ReviewQuestionsCard: React.FC<ReviewQuestionsCardProps> = ({
  title = "VIVA & PRACTICAL EXAMINATION REVIEW QUESTIONS",
  questions,
}) => {
  const [revealed, setRevealed] = useState<Record<string, boolean>>({});

  const toggleReveal = (id: string) => {
    setRevealed((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  return (
    <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
      <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
        <div className="eyebrow">{title}</div>
        <span className="small muted">
          Click any question to reveal model answer & examiner talking points.
        </span>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
        {questions.map((q, idx) => {
          const isOpen = Boolean(revealed[q.id]);
          return (
            <div
              key={q.id}
              style={{
                border: "1px solid var(--border)",
                borderRadius: "6px",
                background: "var(--card)",
                overflow: "hidden",
                transition: "border-color 0.15s ease",
              }}
            >
              <button
                type="button"
                onClick={() => toggleReveal(q.id)}
                style={{
                  width: "100%",
                  textAlign: "left",
                  padding: "14px 16px",
                  background: isOpen ? "var(--bg)" : "transparent",
                  border: "none",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "12px",
                  cursor: "pointer",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                  <span
                    style={{
                      fontFamily: "var(--font-mono, monospace)",
                      fontSize: "12px",
                      fontWeight: 700,
                      color: "var(--accent)",
                    }}
                  >
                    Q{idx + 1}.
                  </span>
                  <span style={{ fontSize: "14px", fontWeight: 600, color: "var(--ink)" }}>
                    {q.question}
                  </span>
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <span
                    className="badge small"
                    style={{
                      textTransform: "uppercase",
                      fontSize: "10px",
                    }}
                  >
                    {q.type}
                  </span>
                  <span style={{ fontSize: "14px", color: "var(--muted)" }}>
                    {isOpen ? "▲" : "▼"}
                  </span>
                </div>
              </button>

              {isOpen && (
                <div
                  style={{
                    padding: "14px 16px",
                    borderTop: "1px solid var(--border)",
                    background: "var(--card)",
                    display: "flex",
                    flexDirection: "column",
                    gap: "10px",
                  }}
                >
                  <div>
                    <div className="small muted" style={{ fontWeight: 700, marginBottom: "4px" }}>
                      MODEL ANSWER / SOLUTION:
                    </div>
                    <div style={{ fontSize: "13px", lineHeight: "1.6", color: "var(--ink)" }}>
                      {q.modelAnswer}
                    </div>
                  </div>

                  {q.keyTalkingPoints && q.keyTalkingPoints.length > 0 && (
                    <div
                      style={{
                        background: "var(--bg)",
                        padding: "10px 12px",
                        borderRadius: "4px",
                        border: "1px solid var(--border)",
                      }}
                    >
                      <div className="small" style={{ fontWeight: 700, color: "var(--accent)", marginBottom: "4px" }}>
                        EXAMINER TALKING POINTS:
                      </div>
                      <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "12px", lineHeight: "1.6" }}>
                        {q.keyTalkingPoints.map((pt, pIdx) => (
                          <li key={pIdx}>{pt}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
