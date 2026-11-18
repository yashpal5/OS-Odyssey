import React from "react";
import { Link } from "react-router-dom";
import { MermaidDiagram } from "./MermaidDiagram";

interface MarkdownLessonProps {
  content: string;
}

export const MarkdownLesson: React.FC<MarkdownLessonProps> = ({ content }) => {
  const lines = content.split("\n");
  const elements: React.ReactNode[] = [];

  let i = 0;
  while (i < lines.length) {
    const line = lines[i];

    // Horizontal Rule
    if (/^(\*\*\*|---|___)$/.test(line.trim())) {
      elements.push(
        <hr
          key={i}
          style={{
            border: "none",
            borderTop: "1px solid var(--border, #E4DFD5)",
            margin: "24px 0",
          }}
        />
      );
      i++;
      continue;
    }

    // Headers
    if (line.startsWith("# ")) {
      elements.push(
        <h1
          key={i}
          className="page-title"
          style={{ marginTop: "24px", marginBottom: "12px", fontSize: "28px" }}
        >
          {line.replace(/^#\s+/, "")}
        </h1>
      );
      i++;
      continue;
    }
    if (line.startsWith("## ")) {
      elements.push(
        <h2
          key={i}
          className="section-title"
          style={{
            marginTop: "28px",
            marginBottom: "14px",
            borderBottom: "1px solid var(--border, #E4DFD5)",
            paddingBottom: "8px",
            fontSize: "20px",
            color: "var(--ink, #111318)",
          }}
        >
          {line.replace(/^##\s+/, "")}
        </h2>
      );
      i++;
      continue;
    }
    if (line.startsWith("### ")) {
      elements.push(
        <h3
          key={i}
          style={{
            fontSize: "16px",
            fontWeight: 700,
            marginTop: "20px",
            marginBottom: "8px",
            color: "var(--ink, #111318)",
          }}
        >
          {line.replace(/^###\s+/, "")}
        </h3>
      );
      i++;
      continue;
    }
    if (line.startsWith("#### ")) {
      elements.push(
        <h4
          key={i}
          style={{
            fontSize: "14px",
            fontWeight: 700,
            marginTop: "16px",
            marginBottom: "6px",
            color: "var(--muted, #64748B)",
          }}
        >
          {line.replace(/^####\s+/, "")}
        </h4>
      );
      i++;
      continue;
    }

    // Code blocks / Mermaid diagrams
    if (line.startsWith("```")) {
      const lang = line.replace(/^```/, "").trim();
      const codeLines: string[] = [];
      i++;
      while (i < lines.length && !lines[i].startsWith("```")) {
        codeLines.push(lines[i]);
        i++;
      }
      i++; // skip closing ```
      const codeStr = codeLines.join("\n");

      if (lang === "mermaid") {
        elements.push(
          <MermaidDiagram
            key={i}
            chart={codeStr}
            title="ARCHITECTURAL WORKFLOW DIAGRAM"
            caption="Process and data flow within the operating system architecture"
          />
        );
      } else {
        elements.push(
          <pre
            key={i}
            style={{
              background: "#111318",
              color: "#F3F0E8",
              padding: "16px 20px",
              borderRadius: "8px",
              fontFamily: "monospace",
              fontSize: "13px",
              overflowX: "auto",
              margin: "14px 0",
              lineHeight: "1.5",
              border: "1px solid #2D3139",
            }}
          >
            <code>{codeStr}</code>
          </pre>
        );
      }
      continue;
    }

    // Markdown Tables
    if (line.trim().startsWith("|") && line.trim().endsWith("|")) {
      const tableLines: string[] = [];
      while (
        i < lines.length &&
        lines[i].trim().startsWith("|") &&
        lines[i].trim().endsWith("|")
      ) {
        tableLines.push(lines[i].trim());
        i++;
      }

      if (tableLines.length >= 2) {
        const headerCells = tableLines[0]
          .split("|")
          .slice(1, -1)
          .map((c) => c.trim());
        // second line is separator |---|---|
        const bodyLines = tableLines.slice(2);

        elements.push(
          <div
            key={i}
            style={{
              overflowX: "auto",
              margin: "16px 0",
              borderRadius: "8px",
              border: "1px solid var(--border, #E4DFD5)",
            }}
          >
            <table
              className="table"
              style={{
                width: "100%",
                borderCollapse: "collapse",
                fontSize: "13px",
                background: "var(--card, #FBFAF6)",
              }}
            >
              <thead>
                <tr style={{ background: "var(--bg, #F3F0E8)", borderBottom: "2px solid var(--border, #E4DFD5)" }}>
                  {headerCells.map((h, hIdx) => (
                    <th
                      key={hIdx}
                      style={{
                        padding: "10px 14px",
                        fontWeight: 700,
                        textAlign: "left",
                        color: "var(--ink, #111318)",
                      }}
                    >
                      {renderInlineMarkdown(h)}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {bodyLines.map((rowLine, rIdx) => {
                  const cells = rowLine
                    .split("|")
                    .slice(1, -1)
                    .map((c) => c.trim());
                  return (
                    <tr
                      key={rIdx}
                      style={{
                        borderBottom: "1px solid var(--border, #E4DFD5)",
                        background: rIdx % 2 === 1 ? "var(--bg, #F3F0E8)" : "transparent",
                      }}
                    >
                      {cells.map((cell, cIdx) => (
                        <td
                          key={cIdx}
                          style={{
                            padding: "10px 14px",
                            verticalAlign: "top",
                            lineHeight: "1.5",
                          }}
                        >
                          {renderInlineMarkdown(cell)}
                        </td>
                      ))}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        );
      }
      continue;
    }

    // Alerts (> [!TIP], > [!WARNING], > [!NOTE], > [!IMPORTANT])
    if (line.startsWith("> [!")) {
      const typeMatch = line.match(/^>\s+\[!(TIP|WARNING|NOTE|IMPORTANT|CAUTION)\]/);
      const alertType = typeMatch ? typeMatch[1] : "NOTE";
      const quoteLines: string[] = [];
      i++;
      while (i < lines.length && lines[i].startsWith(">")) {
        quoteLines.push(lines[i].replace(/^>\s?/, ""));
        i++;
      }
      const alertBody = quoteLines.join("\n");

      let alertBg = "#EFF6FF";
      let alertBorder = "#93C5FD";
      let alertColor = "#1E40AF";
      if (alertType === "TIP") {
        alertBg = "#ECFDF5";
        alertBorder = "#6EE7B7";
        alertColor = "#065F46";
      } else if (alertType === "WARNING" || alertType === "CAUTION") {
        alertBg = "#FEF2F2";
        alertBorder = "#FCA5A5";
        alertColor = "#991B1B";
      } else if (alertType === "IMPORTANT") {
        alertBg = "#FFFBEB";
        alertBorder = "#FCD34D";
        alertColor = "#92400E";
      }

      elements.push(
        <div
          key={i}
          className="card"
          style={{
            background: alertBg,
            borderColor: alertBorder,
            color: alertColor,
            padding: "14px 18px",
            margin: "14px 0",
            borderLeft: `5px solid ${alertBorder}`,
            borderRadius: "6px",
          }}
        >
          <div style={{ fontWeight: 700, fontSize: "12px", letterSpacing: "0.06em", marginBottom: "6px" }}>
            {alertType}:
          </div>
          <div style={{ fontSize: "14px", lineHeight: "1.6" }}>
            {renderInlineMarkdown(alertBody)}
          </div>
        </div>
      );
      continue;
    }

    // Unordered lists
    if (line.startsWith("- ") || line.startsWith("* ")) {
      const listItems: string[] = [];
      while (i < lines.length && (lines[i].startsWith("- ") || lines[i].startsWith("* "))) {
        listItems.push(lines[i].replace(/^[-*]\s+/, ""));
        i++;
      }
      elements.push(
        <ul key={i} style={{ margin: "8px 0 16px 22px", display: "flex", flexDirection: "column", gap: "6px" }}>
          {listItems.map((item, idx) => (
            <li key={idx} style={{ fontSize: "14px", lineHeight: "1.6" }}>
              {renderInlineMarkdown(item)}
            </li>
          ))}
        </ul>
      );
      continue;
    }

    // Numbered lists
    if (/^\d+\.\s+/.test(line)) {
      const listItems: string[] = [];
      while (i < lines.length && /^\d+\.\s+/.test(lines[i])) {
        listItems.push(lines[i].replace(/^\d+\.\s+/, ""));
        i++;
      }
      elements.push(
        <ol key={i} style={{ margin: "8px 0 16px 22px", display: "flex", flexDirection: "column", gap: "6px" }}>
          {listItems.map((item, idx) => (
            <li key={idx} style={{ fontSize: "14px", lineHeight: "1.6" }}>
              {renderInlineMarkdown(item)}
            </li>
          ))}
        </ol>
      );
      continue;
    }

    // Plain paragraphs
    if (line.trim().length > 0) {
      elements.push(
        <p key={i} style={{ margin: "8px 0", fontSize: "14px", lineHeight: "1.75", color: "var(--ink, #111318)" }}>
          {renderInlineMarkdown(line)}
        </p>
      );
    }
    i++;
  }

  return <div className="stack" style={{ gap: "4px" }}>{elements}</div>;
};

// Inline parser for bold, italic, inline code, and links
function renderInlineMarkdown(text: string): React.ReactNode {
  const parts: React.ReactNode[] = [];
  // Tokenize regex for [text](url), **bold**, *italic*, and `code`
  const tokenRegex = /(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  const segments = text.split(tokenRegex);

  segments.forEach((seg, idx) => {
    if (!seg) return;
    if (seg.startsWith("[") && seg.includes("](")) {
      const match = seg.match(/\[([^\]]+)\]\(([^)]+)\)/);
      if (match) {
        const linkText = match[1];
        const url = match[2];
        if (url.startsWith("/")) {
          parts.push(
            <Link
              key={idx}
              to={url}
              style={{
                color: "var(--accent, #EF6B3A)",
                fontWeight: 600,
                textDecoration: "underline",
                textUnderlineOffset: "2px",
              }}
            >
              {linkText}
            </Link>
          );
        } else {
          parts.push(
            <a
              key={idx}
              href={url}
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: "var(--accent, #EF6B3A)", textDecoration: "underline" }}
            >
              {linkText}
            </a>
          );
        }
        return;
      }
    }
    if (seg.startsWith("**") && seg.endsWith("**")) {
      parts.push(<strong key={idx}>{seg.slice(2, -2)}</strong>);
      return;
    }
    if (seg.startsWith("*") && seg.endsWith("*") && seg.length > 2) {
      parts.push(<em key={idx}>{seg.slice(1, -1)}</em>);
      return;
    }
    if (seg.startsWith("`") && seg.endsWith("`")) {
      parts.push(
        <code
          key={idx}
          style={{
            background: "var(--bg, #F3F0E8)",
            border: "1px solid var(--border, #E4DFD5)",
            padding: "2px 6px",
            borderRadius: "4px",
            fontFamily: "monospace",
            fontSize: "12px",
            color: "var(--ink, #111318)",
          }}
        >
          {seg.slice(1, -1)}
        </code>
      );
      return;
    }
    parts.push(seg);
  });

  return parts;
}
