import React from "react";

export interface TabOption {
  id: string;
  label: string;
  badge?: string | number;
  icon?: string;
}

export interface LabTabsProps {
  tabs: TabOption[];
  activeTab: string;
  onChange: (tabId: string) => void;
}

export const LabTabs: React.FC<LabTabsProps> = ({ tabs, activeTab, onChange }) => {
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: "4px",
        borderBottom: "1px solid var(--border)",
        paddingBottom: "2px",
        marginBottom: "16px",
        overflowX: "auto",
      }}
      role="tablist"
    >
      {tabs.map((tab) => {
        const isActive = tab.id === activeTab;
        return (
          <button
            key={tab.id}
            role="tab"
            aria-selected={isActive}
            type="button"
            onClick={() => onChange(tab.id)}
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "8px",
              padding: "10px 16px",
              border: "none",
              borderBottom: isActive ? "3px solid var(--accent, #EF6B3A)" : "3px solid transparent",
              background: "transparent",
              color: isActive ? "var(--ink, #111318)" : "var(--muted, #666)",
              fontWeight: isActive ? 700 : 500,
              fontSize: "14px",
              cursor: "pointer",
              transition: "all 0.15s ease",
              whiteSpace: "nowrap",
            }}
          >
            {tab.icon && <span>{tab.icon}</span>}
            <span>{tab.label}</span>
            {tab.badge !== undefined && (
              <span
                style={{
                  fontSize: "11px",
                  padding: "1px 6px",
                  borderRadius: "10px",
                  background: isActive ? "var(--accent, #EF6B3A)" : "var(--border)",
                  color: isActive ? "#FFFFFF" : "var(--ink)",
                  fontWeight: 700,
                }}
              >
                {tab.badge}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
};
