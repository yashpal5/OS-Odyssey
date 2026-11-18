import React from "react";
import { MermaidDiagram } from "../MermaidDiagram";

export interface TheoryFlowchartPanelProps {
  aim: string;
  prerequisites?: string[];
  algorithmDescription: string;
  pseudocode?: string;
  formulas?: { name: string; formula: string; note?: string }[];
  flowchartMermaid?: string;
  pitfalls?: string[];
  complexity?: {
    time: string;
    space: string;
    preemptive: boolean;
  };
}

export const TheoryFlowchartPanel: React.FC<TheoryFlowchartPanelProps> = ({
  aim,
  prerequisites,
  algorithmDescription,
  pseudocode,
  formulas,
  flowchartMermaid,
  pitfalls,
  complexity,
}) => {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
      {/* Aim & Complexity Header Card */}
      <div
        className="card"
        style={{
          background: "var(--card)",
          border: "1px solid var(--border)",
          borderRadius: "8px",
          padding: "20px",
          display: "flex",
          flexDirection: "column",
          gap: "12px",
        }}
      >
        <div className="eyebrow" style={{ color: "var(--accent)" }}>
          LABORATORY AIM & THEORETICAL FOUNDATION
        </div>
        <p style={{ margin: 0, fontSize: "15px", lineHeight: "1.6", fontWeight: 500 }}>
          {aim}
        </p>

        {complexity && (
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))",
              gap: "10px",
              marginTop: "8px",
              paddingTop: "12px",
              borderTop: "1px solid var(--border)",
            }}
          >
            <div>
              <div className="small muted">TIME COMPLEXITY</div>
              <div style={{ fontFamily: "var(--font-mono, monospace)", fontWeight: 700 }}>
                {complexity.time}
              </div>
            </div>
            <div>
              <div className="small muted">SPACE COMPLEXITY</div>
              <div style={{ fontFamily: "var(--font-mono, monospace)", fontWeight: 700 }}>
                {complexity.space}
              </div>
            </div>
            <div>
              <div className="small muted">DISCIPLINE</div>
              <div style={{ fontWeight: 700 }}>
                {complexity.preemptive ? "Preemptive" : "Non-Preemptive"}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Two Column Layout: Flowchart & Logic */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: flowchartMermaid ? "1fr 1fr" : "1fr",
          gap: "20px",
          alignItems: "start",
        }}
      >
        {/* Left: Logic & Pseudocode */}
        <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
          <div className="card stack" style={{ gap: "10px" }}>
            <div className="eyebrow">ALGORITHM LOGIC & EXECUTION RULES</div>
            <div style={{ fontSize: "14px", lineHeight: "1.6" }}>
              {algorithmDescription}
            </div>

            {prerequisites && prerequisites.length > 0 && (
              <div style={{ marginTop: "8px" }}>
                <div className="small muted" style={{ fontWeight: 700, marginBottom: "4px" }}>
                  PREREQUISITE CONCEPTS:
                </div>
                <ul style={{ margin: 0, paddingLeft: "20px", fontSize: "13px", lineHeight: "1.6" }}>
                  {prerequisites.map((p, i) => (
                    <li key={i}>{p}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {pseudocode && (
            <div className="card stack" style={{ gap: "8px" }}>
              <div className="eyebrow">FORMAL PSEUDOCODE</div>
              <pre
                style={{
                  background: "var(--bg)",
                  border: "1px solid var(--border)",
                  borderRadius: "6px",
                  padding: "12px 14px",
                  fontSize: "12px",
                  fontFamily: "var(--font-mono, monospace)",
                  lineHeight: "1.5",
                  overflowX: "auto",
                  margin: 0,
                }}
              >
                {pseudocode}
              </pre>
            </div>
          )}
        </div>

        {/* Right: Mermaid Flowchart */}
        {flowchartMermaid && (
          <div className="card stack" style={{ gap: "10px" }}>
            <div className="eyebrow">DECISION FLOWCHART</div>
            <div
              style={{
                background: "var(--bg)",
                border: "1px solid var(--border)",
                borderRadius: "6px",
                padding: "16px",
                overflowX: "auto",
              }}
            >
              <MermaidDiagram chart={flowchartMermaid} />
            </div>
          </div>
        )}
      </div>

      {/* Formulas & University Pitfalls */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: "20px",
        }}
      >
        {/* Mathematical Formulas */}
        {formulas && formulas.length > 0 && (
          <div className="card stack" style={{ gap: "10px" }}>
            <div className="eyebrow">STANDARD UNIVERSITY FORMULAS</div>
            <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
              {formulas.map((f, i) => (
                <div
                  key={i}
                  style={{
                    background: "var(--bg)",
                    border: "1px solid var(--border)",
                    borderRadius: "6px",
                    padding: "10px 14px",
                  }}
                >
                  <div style={{ fontSize: "12px", fontWeight: 700, color: "var(--ink)", marginBottom: "4px" }}>
                    {f.name}
                  </div>
                  <div
                    style={{
                      fontFamily: "var(--font-mono, monospace)",
                      fontSize: "13px",
                      color: "var(--accent)",
                      fontWeight: 700,
                    }}
                  >
                    {f.formula}
                  </div>
                  {f.note && (
                    <div className="small muted" style={{ marginTop: "4px", fontSize: "11px" }}>
                      {f.note}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Common Pitfalls in Examinations */}
        {pitfalls && pitfalls.length > 0 && (
          <div
            className="card stack"
            style={{
              gap: "10px",
              background: "#FFFBF7",
              borderColor: "#FED7AA",
            }}
          >
            <div className="eyebrow" style={{ color: "#C2410C" }}>
              ⚠️ COMMON UNIVERSITY EXAM PITFALLS
            </div>
            <ul style={{ margin: 0, paddingLeft: "20px", fontSize: "13px", lineHeight: "1.6" }}>
              {pitfalls.map((pitfall, i) => (
                <li key={i} style={{ marginBottom: "6px" }}>
                  {pitfall}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};
