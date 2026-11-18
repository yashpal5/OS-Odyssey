import React from "react";

export interface MetricCardProps {
  label: string;
  value: string | number;
  unit?: string;
  formula?: string;
  trend?: "good" | "neutral" | "bad";
  trendNote?: string;
  highlight?: boolean;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  label,
  value,
  unit,
  formula,
  trend = "neutral",
  trendNote,
  highlight = false,
}) => {
  const getTrendColor = () => {
    switch (trend) {
      case "good":
        return "#10B981";
      case "bad":
        return "#EF4444";
      default:
        return "var(--ink)";
    }
  };

  return (
    <div
      style={{
        background: highlight ? "#FFFBF6" : "var(--card)",
        border: highlight ? "1px solid var(--accent, #EF6B3A)" : "1px solid var(--border)",
        borderRadius: "8px",
        padding: "14px 16px",
        display: "flex",
        flexDirection: "column",
        gap: "4px",
        boxShadow: highlight ? "0 2px 6px rgba(239, 107, 58, 0.1)" : "0 1px 3px rgba(0,0,0,0.03)",
        position: "relative",
      }}
    >
      <div
        style={{
          fontFamily: "var(--font-mono, monospace)",
          fontSize: "11px",
          fontWeight: 700,
          color: "var(--muted, #666)",
          textTransform: "uppercase",
          letterSpacing: "0.05em",
        }}
      >
        {label}
      </div>

      <div style={{ display: "flex", alignItems: "baseline", gap: "6px", margin: "2px 0" }}>
        <span
          style={{
            fontSize: "24px",
            fontWeight: 800,
            color: getTrendColor(),
            fontFamily: "var(--font-mono, monospace)",
            letterSpacing: "-0.02em",
          }}
        >
          {typeof value === "number" ? (Number.isInteger(value) ? value : value.toFixed(2)) : value}
        </span>
        {unit && (
          <span
            style={{
              fontSize: "13px",
              fontWeight: 600,
              color: "var(--muted)",
            }}
          >
            {unit}
          </span>
        )}
      </div>

      {formula && (
        <div
          style={{
            fontSize: "11px",
            fontFamily: "var(--font-mono, monospace)",
            color: "var(--muted)",
            background: "var(--bg)",
            padding: "2px 6px",
            borderRadius: "4px",
            width: "fit-content",
            marginTop: "2px",
          }}
        >
          {formula}
        </div>
      )}

      {trendNote && (
        <div style={{ fontSize: "11px", color: getTrendColor(), fontWeight: 600, marginTop: "2px" }}>
          {trendNote}
        </div>
      )}
    </div>
  );
};
