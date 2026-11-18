import React from "react";
import { MetricCard, MetricCardProps } from "./MetricCard";

export interface MetricsGridProps {
  title?: string;
  metrics: MetricCardProps[];
  columns?: string; // e.g. "repeat(auto-fit, minmax(180px, 1fr))"
}

export const MetricsGrid: React.FC<MetricsGridProps> = ({
  title,
  metrics,
  columns = "repeat(auto-fit, minmax(180px, 1fr))",
}) => {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
      {title && (
        <div
          style={{
            fontFamily: "var(--font-mono, monospace)",
            fontSize: "12px",
            fontWeight: 800,
            color: "var(--ink)",
            letterSpacing: "0.05em",
            textTransform: "uppercase",
          }}
        >
          {title}
        </div>
      )}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: columns,
          gap: "12px",
        }}
      >
        {metrics.map((m, idx) => (
          <MetricCard key={idx} {...m} />
        ))}
      </div>
    </div>
  );
};
