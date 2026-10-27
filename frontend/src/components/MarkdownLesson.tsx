import React from "react";
import { Link } from "react-router-dom";

interface MarkdownLessonProps {
  content: string;
}

export const MarkdownLesson: React.FC<MarkdownLessonProps> = ({ content }) => {
  // Parse lines into logical blocks
  const lines = content.split("\n");
  const elements: React.ReactNode[] = [];

  let i = 0;
  while (i < lines.length) {
    const line = lines[i];

    // Headers
    if (line.startsWith("# ")) {
      elements.push(
        <h1 key={i} className="page-title" style={{ marginTop: "24px", marginBottom: "8px" }}>
          {line.replace(/^#\s+/, "")}
        </h1>
      );
      i++;
      continue;
    }
    if (line.startsWith("## ")) {
      elements.push(
        <h2 key={i} className="section-title" style={{ marginTop: "24px", marginBottom: "12px", borderBottom: "1px solid var(--border)", paddingBottom: "6px" }}>
          {line.replace(/^##\s+/, "")}
        </h2>
      );
      i++;
      continue;
    }
    if (line.startsWith("### ")) {
      elements.push(
        <h3 key={i} style={{ fontSize: "16px", fontWeight: 700, marginTop: "16px", marginBottom: "8px" }}>
          {line.replace(/^###\s+/, "")}
        </h3>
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
          <div
            key={i}
            className="card"
            style={{
              background: "var(--bg)",
              border: "1px dashed var(--accent)",
              padding: "20px",
              margin: "16px 0",
              textAlign: "center",
            }}
          >
            <div className="eyebrow" style={{ marginBottom: "8px", color: "var(--accent)" }}>
              ARCHITECTURAL WORKFLOW DIAGRAM
            </div>
            <pre
              style={{
                fontFamily: "monospace",
                fontSize: "12px",
                lineHeight: "1.6",
                margin: 0,
                textAlign: "left",
                display: "inline-block",
                background: "var(--card)",
                padding: "12px 18px",
                borderRadius: "6px",
                border: "1px solid var(--border)",
              }}
            >
              {codeStr}
            </pre>
          </div>
        );
      } else {
        elements.push(
          <pre
            key={i}
            style={{
              background: "#111318",
              color: "#F3F0E8",
              padding: "14px 18px",
              borderRadius: "6px",
              fontFamily: "monospace",
              fontSize: "13px",
              overflowX: "auto",
              margin: "12px 0",
            }}
          >
            <code>{codeStr}</code>
          </pre>
        );
      }
      continue;
    }

    // Alerts (> [!TIP], > [!WARNING], > [!NOTE])
    if (line.startsWith("> [!")) {
      const typeMatch = line.match(/^>\s+\[!(TIP|WARNING|NOTE|IMPORTANT)\]/);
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
      } else if (alertType === "WARNING") {
        alertBg = "#FEF2F2";
        alertBorder = "#FCA5A5";
        alertColor = "#991B1B";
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
          }}
        >
          <div style={{ fontWeight: 700, fontSize: "12px", letterSpacing: "0.06em", marginBottom: "4px" }}>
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
        <ul key={i} style={{ margin: "8px 0 16px 20px", display: "flex", flexDirection: "column", gap: "6px" }}>
          {listItems.map((item, idx) => (
            <li key={idx} style={{ fontSize: "14px", lineHeight: "1.5" }}>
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
        <ol key={i} style={{ margin: "8px 0 16px 20px", display: "flex", flexDirection: "column", gap: "6px" }}>
          {listItems.map((item, idx) => (
            <li key={idx} style={{ fontSize: "14px", lineHeight: "1.5" }}>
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
        <p key={i} style={{ margin: "8px 0", fontSize: "14px", lineHeight: "1.7", color: "var(--ink)" }}>
          {renderInlineMarkdown(line)}
        </p>
      );
    }
    i++;
  }

  return <div className="stack" style={{ gap: "4px" }}>{elements}</div>;
};

// Simple inline parser for bold, inline code, and links
function renderInlineMarkdown(text: string): React.ReactNode {
  const parts: React.ReactNode[] = [];
  // Tokenize regex for [text](url), **bold**, and `code`
  const tokenRegex = /(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|`[^`]+`)/g;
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
            <Link key={idx} to={url} style={{ color: "var(--accent)", fontWeight: 600, textDecoration: "underline" }}>
              {linkText}
            </Link>
          );
        } else {
          parts.push(
            <a key={idx} href={url} target="_blank" rel="noopener noreferrer" style={{ color: "var(--accent)" }}>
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
    if (seg.startsWith("`") && seg.endsWith("`")) {
      parts.push(
        <code
          key={idx}
          style={{
            background: "var(--bg)",
            border: "1px solid var(--border)",
            padding: "1px 5px",
            borderRadius: "4px",
            fontFamily: "monospace",
            fontSize: "12px",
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
