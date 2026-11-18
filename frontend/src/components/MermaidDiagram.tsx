import React, { useEffect, useId, useRef, useState } from "react";
import mermaid from "mermaid";

interface MermaidDiagramProps {
  chart: string;
  title?: string;
  caption?: string;
}

// Initialize mermaid once with clean academic styling
mermaid.initialize({
  startOnLoad: false,
  theme: "base",
  securityLevel: "loose",
  themeVariables: {
    primaryColor: "#FFF4ED",
    primaryTextColor: "#111318",
    primaryBorderColor: "#EF6B3A",
    lineColor: "#2D3139",
    secondaryColor: "#EFF6FF",
    tertiaryColor: "#F3F0E8",
    fontFamily: "inherit",
    fontSize: "13px",
    nodeBorder: "#EF6B3A",
    clusterBkg: "#F9F8F5",
    clusterBorder: "#D8D3C8",
    edgeLabelBackground: "#FFFFFF",
  },
  flowchart: {
    htmlLabels: true,
    curve: "basis",
    padding: 16,
  },
  sequence: {
    actorFontSize: 13,
    noteFontSize: 12,
  },
});

export const MermaidDiagram: React.FC<MermaidDiagramProps> = ({ chart, title, caption }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const [svgHtml, setSvgHtml] = useState<string>("");
  const [hasError, setHasError] = useState<boolean>(false);
  const [zoom, setZoom] = useState<number>(1);
  const rawId = useId();
  const diagramId = `mermaid-${rawId.replace(/[^a-zA-Z0-9_-]/g, "")}`;

  useEffect(() => {
    let isMounted = true;
    const cleanChart = chart.trim();

    if (!cleanChart) {
      setSvgHtml("");
      return;
    }

    const renderDiagram = async () => {
      try {
        setHasError(false);
        const { svg } = await mermaid.render(diagramId, cleanChart);
        if (isMounted) {
          // Clean SVG string and inject responsive attributes
          const responsiveSvg = svg.replace(
            /<svg\s+([^>]+)>/i,
            `<svg $1 style="max-width: 100%; height: auto; display: block; margin: 0 auto;">`
          );
          setSvgHtml(responsiveSvg);
        }
      } catch (err) {
        console.warn("Mermaid rendering fallback for chart:", err);
        if (isMounted) {
          setHasError(true);
        }
      }
    };

    renderDiagram();

    return () => {
      isMounted = false;
    };
  }, [chart, diagramId]);

  return (
    <div
      className="card"
      style={{
        background: "var(--card, #FBFAF6)",
        border: "1px solid var(--border, #E4DFD5)",
        borderRadius: "8px",
        margin: "18px 0",
        padding: "16px 20px",
        overflow: "hidden",
      }}
    >
      <div
        className="row"
        style={{
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: "1px solid var(--border, #E4DFD5)",
          paddingBottom: "10px",
          marginBottom: "14px",
        }}
      >
        <div className="row" style={{ gap: "8px", alignItems: "center" }}>
          <span
            style={{
              display: "inline-block",
              width: "8px",
              height: "8px",
              borderRadius: "50%",
              background: "var(--accent, #EF6B3A)",
            }}
          />
          <span
            className="eyebrow"
            style={{
              margin: 0,
              fontSize: "11px",
              fontWeight: 700,
              color: "var(--accent, #EF6B3A)",
              letterSpacing: "0.08em",
            }}
          >
            {title || "ARCHITECTURAL WORKFLOW DIAGRAM"}
          </span>
        </div>

        {/* Zoom controls */}
        <div className="row" style={{ gap: "6px" }}>
          <button
            type="button"
            className="btn btn-sm"
            style={{ padding: "2px 8px", fontSize: "11px", height: "24px" }}
            onClick={() => setZoom((z) => Math.max(0.6, Math.round((z - 0.15) * 100) / 100))}
            title="Zoom Out"
          >
            −
          </button>
          <span className="small muted" style={{ fontSize: "11px", minWidth: "36px", textAlign: "center" }}>
            {Math.round(zoom * 100)}%
          </span>
          <button
            type="button"
            className="btn btn-sm"
            style={{ padding: "2px 8px", fontSize: "11px", height: "24px" }}
            onClick={() => setZoom((z) => Math.min(1.8, Math.round((z + 0.15) * 100) / 100))}
            title="Zoom In"
          >
            +
          </button>
          {zoom !== 1 && (
            <button
              type="button"
              className="btn btn-sm"
              style={{ padding: "2px 8px", fontSize: "10px", height: "24px" }}
              onClick={() => setZoom(1)}
              title="Reset Zoom"
            >
              Reset
            </button>
          )}
        </div>
      </div>

      {hasError ? (
        <div
          style={{
            padding: "20px",
            background: "var(--bg, #F3F0E8)",
            borderRadius: "6px",
            textAlign: "center",
            color: "var(--muted, #64748B)",
            fontSize: "13px",
          }}
        >
          <div style={{ fontWeight: 600, marginBottom: "4px" }}>Visual Diagram Flow</div>
          <p style={{ margin: 0, fontSize: "12px" }}>
            This concept illustrates the component interaction and control-flow transitions between system components.
          </p>
        </div>
      ) : svgHtml ? (
        <div
          ref={containerRef}
          style={{
            overflowX: "auto",
            overflowY: "hidden",
            padding: "12px 6px",
            display: "flex",
            justifyContent: "center",
            transformOrigin: "center top",
            transform: zoom !== 1 ? `scale(${zoom})` : undefined,
            transition: "transform 0.15s ease",
          }}
          dangerouslySetInnerHTML={{ __html: svgHtml }}
        />
      ) : (
        <div style={{ padding: "24px", textAlign: "center", color: "var(--muted)" }} className="small">
          Rendering architectural diagram...
        </div>
      )}

      {caption && (
        <div
          style={{
            borderTop: "1px dashed var(--border, #E4DFD5)",
            paddingTop: "10px",
            marginTop: "12px",
            fontSize: "12px",
            color: "var(--muted, #64748B)",
            fontStyle: "italic",
            textAlign: "center",
          }}
        >
          Figure: {caption}
        </div>
      )}
    </div>
  );
};
