import React, { useEffect } from "react";

export interface SimulationToolbarProps {
  currentStep: number;
  totalSteps: number;
  isPlaying: boolean;
  onPlayPause: () => void;
  onFirst: () => void;
  onPrev: () => void;
  onNext: () => void;
  onLast: () => void;
  onReset: () => void;
  speed: number;
  onSpeedChange: (speed: number) => void;
  onSeek?: (step: number) => void;
  disabled?: boolean;
}

export const SimulationToolbar: React.FC<SimulationToolbarProps> = ({
  currentStep,
  totalSteps,
  isPlaying,
  onPlayPause,
  onFirst,
  onPrev,
  onNext,
  onLast,
  onReset,
  speed,
  onSpeedChange,
  onSeek,
  disabled = false,
}) => {
  // Keyboard navigation hotkeys (Left/Right arrow, Space)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Don't capture when typing in inputs/textareas
      if (
        document.activeElement?.tagName === "INPUT" ||
        document.activeElement?.tagName === "TEXTAREA" ||
        disabled
      ) {
        return;
      }
      if (e.code === "Space") {
        e.preventDefault();
        onPlayPause();
      } else if (e.code === "ArrowLeft") {
        e.preventDefault();
        onPrev();
      } else if (e.code === "ArrowRight") {
        e.preventDefault();
        onNext();
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [disabled, onPlayPause, onPrev, onNext]);

  const progressPercent = totalSteps > 0 ? (currentStep / totalSteps) * 100 : 0;

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "10px",
        background: "var(--card)",
        border: "1px solid var(--border)",
        borderRadius: "8px",
        padding: "12px 16px",
        boxShadow: "0 1px 3px rgba(0,0,0,0.04)",
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
        }}
      >
        {/* Playback Button Group */}
        <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
          <button
            type="button"
            className="btn btn-secondary small"
            onClick={onFirst}
            disabled={disabled || currentStep === 0}
            title="First Step (Home)"
            style={{ padding: "6px 10px" }}
          >
            ⏮ First
          </button>
          <button
            type="button"
            className="btn btn-secondary small"
            onClick={onPrev}
            disabled={disabled || currentStep === 0}
            title="Previous Step (Left Arrow)"
            style={{ padding: "6px 10px" }}
          >
            ◀ Back
          </button>
          <button
            type="button"
            className="btn btn-primary small"
            onClick={onPlayPause}
            disabled={disabled || totalSteps === 0}
            title="Play / Pause (Spacebar)"
            style={{
              padding: "6px 14px",
              fontWeight: 700,
              minWidth: "80px",
            }}
          >
            {isPlaying ? "⏸ Pause" : "▶ Play"}
          </button>
          <button
            type="button"
            className="btn btn-secondary small"
            onClick={onNext}
            disabled={disabled || currentStep >= totalSteps}
            title="Next Step (Right Arrow)"
            style={{ padding: "6px 10px" }}
          >
            Step ▶
          </button>
          <button
            type="button"
            className="btn btn-secondary small"
            onClick={onLast}
            disabled={disabled || currentStep >= totalSteps}
            title="Jump to End"
            style={{ padding: "6px 10px" }}
          >
            ⏭ Last
          </button>
          <button
            type="button"
            className="btn btn-secondary small"
            onClick={onReset}
            disabled={disabled}
            title="Reset Simulation"
            style={{ padding: "6px 10px", marginLeft: "4px" }}
          >
            ↺ Reset
          </button>
        </div>

        {/* Status Counter & Speed Selector */}
        <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
          {/* Step Counter Badge */}
          <div
            style={{
              fontFamily: "var(--font-mono, monospace)",
              fontSize: "12px",
              fontWeight: 700,
              padding: "4px 10px",
              background: "var(--bg)",
              border: "1px solid var(--border)",
              borderRadius: "4px",
              color: "var(--ink)",
            }}
          >
            Step <span style={{ color: "var(--accent)" }}>{currentStep}</span> / {totalSteps}
          </div>

          {/* Speed Selector */}
          <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
            <span className="small muted" style={{ fontSize: "11px", fontWeight: 600 }}>
              SPEED:
            </span>
            <div style={{ display: "flex", border: "1px solid var(--border)", borderRadius: "4px", overflow: "hidden" }}>
              {[0.5, 1, 2].map((spd) => (
                <button
                  key={spd}
                  type="button"
                  onClick={() => onSpeedChange(spd)}
                  style={{
                    border: "none",
                    background: speed === spd ? "var(--accent)" : "var(--bg)",
                    color: speed === spd ? "#FFFFFF" : "var(--ink)",
                    fontSize: "11px",
                    fontWeight: 700,
                    padding: "4px 8px",
                    cursor: "pointer",
                  }}
                >
                  {spd}x
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Interactive Step Timeline Slider */}
      {totalSteps > 0 && onSeek && (
        <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
          <input
            type="range"
            min={0}
            max={totalSteps}
            value={currentStep}
            onChange={(e) => onSeek(Number(e.target.value))}
            style={{
              flex: 1,
              height: "6px",
              accentColor: "var(--accent, #EF6B3A)",
              cursor: "pointer",
            }}
          />
          <span
            style={{
              fontFamily: "var(--font-mono, monospace)",
              fontSize: "11px",
              color: "var(--muted)",
              minWidth: "40px",
              textAlign: "right",
            }}
          >
            {Math.round(progressPercent)}%
          </span>
        </div>
      )}
    </div>
  );
};
