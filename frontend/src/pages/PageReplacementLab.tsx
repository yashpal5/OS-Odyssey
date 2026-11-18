import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  LabHeader,
  LabTabs,
  MetricsGrid,
  ReviewQuestionsCard,
  SimulationToolbar,
  TheoryFlowchartPanel,
} from "../components/lab";
import { api, ApiError } from "../lib/api";
import { pct } from "../lib/format";
import type { PageAlgorithm, PageReplacementResult } from "../lib/types";

const PRESETS = {
  textbook: {
    label: "Silberschatz Standard (7, 0, 1, 2, 0, 3, 0, 4...)",
    frameCount: 3,
    referenceString: "7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1",
  },
  belady3: {
    label: "Belady's Anomaly (3 Frames -> 9 Faults)",
    frameCount: 3,
    referenceString: "1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5",
  },
  belady4: {
    label: "Belady's Anomaly (4 Frames -> 10 Faults!)",
    frameCount: 4,
    referenceString: "1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5",
  },
  short: {
    label: "Short Reference (1, 2, 3, 1, 4)",
    frameCount: 3,
    referenceString: "1, 2, 3, 1, 4",
  },
};

const PAGE_FLOWCHART = `flowchart TD
    Ref["Incoming Page Reference"] --> Check{"Is Page Present in Physical Frames?"}
    Check -- Yes --> Hit["PAGE HIT<br/>(Increment Hit Count; Update LRU timestamp)"]
    Check -- No --> Fault["PAGE FAULT<br/>(Increment Fault Count; Trap to OS)"]
    Fault --> FreeCheck{"Any Free Frame Available in RAM?"}
    FreeCheck -- Yes --> LoadFree["Load Page directly into Free Frame"]
    FreeCheck -- No --> VictimSelect["Select Victim Frame<br/>(FIFO: oldest / LRU: least recent / OPT: farthest future)"]
    VictimSelect --> DirtyCheck{"Is Victim Modified (Dirty Bit == 1)?"}
    DirtyCheck -- Yes --> WriteDisk["Write Victim back to Secondary Storage"]
    DirtyCheck -- No --> Discard["Discard Clean Frame Immediately"]
    WriteDisk --> Replace["Load Requested Page into Vacated Frame"]
    Discard --> Replace
    Replace --> UpdatePT["Update Page Table (Valid Bit = 1)"]
    LoadFree --> UpdatePT
`;

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "What is Belady's Anomaly, and why can it occur in FIFO page replacement?",
    type: "conceptual" as const,
    modelAnswer:
      "Belady's Anomaly is the counter-intuitive phenomenon where allocating more physical frames to a process causes an increase in total page faults. It occurs in FIFO because FIFO does not possess the 'stack property'—the set of pages in m frames is not guaranteed to be a subset of pages in m+1 frames.",
    keyTalkingPoints: [
      "Classic test string: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5.",
      "3 frames produces 9 page faults; 4 frames produces 10 page faults under FIFO.",
    ],
  },
  {
    id: "q2",
    question: "Why can Belady's Anomaly NEVER occur in LRU or Optimal page replacement?",
    type: "viva" as const,
    modelAnswer:
      "LRU and Optimal are strictly 'Stack Algorithms'. For any reference string, the set of resident pages for an allocation of m frames is always a strict subset of the resident pages for m+1 frames (B(t, m) ⊆ B(t, m+1)). Therefore, adding frames can NEVER increase page faults.",
    keyTalkingPoints: [
      "Mathematical definition of stack property.",
      "LRU stores references in an imaginary stack where recent accesses are pushed to top.",
    ],
  },
  {
    id: "q3",
    question: "What is the role of the Dirty (Modify) Bit during page replacement?",
    type: "viva" as const,
    modelAnswer:
      "The dirty bit indicates whether the page in memory has been written to since being loaded. If dirty=0 (clean), the victim frame can simply be overwritten without disk I/O. If dirty=1 (modified), the OS must write the page back to swap space before reallocating the frame.",
    keyTalkingPoints: [
      "Saves disk write operations, cutting page fault latency in half.",
      "Often combined with reference bit in the Clock / Second-Chance algorithm.",
    ],
  },
  {
    id: "q4",
    question: "Why is the Optimal (OPT/MIN) algorithm practically unimplementable in real systems?",
    type: "conceptual" as const,
    modelAnswer:
      "Optimal page replacement requires evicting the page that will not be accessed for the longest time in the future. General-purpose operating systems cannot predict future memory references of running processes.",
    keyTalkingPoints: [
      "Used primarily as a theoretical benchmark to measure how close practical algorithms (like LRU) perform relative to perfection.",
    ],
  },
];

export const PageReplacementLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("simulator");
  const [algorithm, setAlgorithm] = useState<PageAlgorithm>("fifo");
  const [frameCount, setFrameCount] = useState<number>(3);
  const [refInput, setRefInput] = useState<string>(PRESETS.textbook.referenceString);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<PageReplacementResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  // Playback state
  const [currentStepIdx, setCurrentStepIdx] = useState<number>(0);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [playbackSpeed, setPlaybackSpeed] = useState<number>(1); // 0.5x, 1x, 2x

  const loadPreset = (key: keyof typeof PRESETS) => {
    setFrameCount(PRESETS[key].frameCount);
    setRefInput(PRESETS[key].referenceString);
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    setIsPlaying(false);
    setCurrentStepIdx(0);
    try {
      const parsedRefs = refInput
        .split(/[,\s]+/)
        .map((s) => s.trim())
        .filter((s) => s.length > 0);

      const res = await api.runPageReplacement({
        algorithm,
        frame_count: frameCount,
        reference_string: parsedRefs,
      });
      setResult(res);
      setCurrentStepIdx(0);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  useEffect(() => {
    runSimulation();
  }, [algorithm, frameCount]);

  // Playback timer
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | null = null;
    const delay = Math.round(700 / playbackSpeed);

    if (isPlaying && result && currentStepIdx < result.final_state.steps.length - 1) {
      timer = setTimeout(() => {
        setCurrentStepIdx((prev) => prev + 1);
      }, delay);
    } else if (isPlaying && result && currentStepIdx >= result.final_state.steps.length - 1) {
      setIsPlaying(false);
    }
    return () => {
      if (timer) clearTimeout(timer);
    };
  }, [isPlaying, currentStepIdx, result, playbackSpeed]);

  const activeStep = result?.final_state.steps[currentStepIdx];
  const totalSteps = result ? result.final_state.steps.length - 1 : 0;

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 03"
        category="VIRTUAL MEMORY"
        title="Page Replacement Algorithm Workbench"
        description="Simulate FIFO, LRU, and Optimal page replacement algorithms, inspect physical frame allocation matrices, evaluate hit/fault ratios, and observe Belady's Anomaly."
        theoryLessonId="page-replacement"
        theoryLessonTitle="Page Replacement Algorithms"
        learningObjectives={[
          "Page Fault vs Page Hit Detection",
          "Victim Eviction Policies (FIFO, LRU, OPT)",
          "Belady's Anomaly & Stack Property Verification",
          "Effective Memory Access Time (EAT) Calculations",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "simulator", label: "Paging Workbench & Frame Matrix", icon: "📊" },
          { id: "theory", label: "Theory & Flowchart", icon: "📖" },
          { id: "steptrace", label: "Step Trace & Frame States", icon: "🔍", badge: result?.final_state.steps.length },
          { id: "review", label: "Viva & Review Questions", icon: "📝", badge: REVIEW_QUESTIONS.length },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {error && (
        <div className="card" style={{ background: "#FEF2F2", borderColor: "#FCA5A5", color: "#991B1B" }}>
          <strong>Error [{error.code}]:</strong> {error.message}
        </div>
      )}

      {/* TAB 1: WORKBENCH & FRAME MATRIX */}
      {activeTab === "simulator" && (
        <div className="stack" style={{ gap: "20px" }}>
          {/* Main 65% / 35% Grid */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "minmax(0, 2fr) minmax(320px, 1fr)",
              gap: "20px",
              alignItems: "start",
            }}
          >
            {/* Left 65%: Configuration and Matrix */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Algorithm Configuration Bar */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <div className="eyebrow">REPLACEMENT STRATEGY & REFERENCE STREAM</div>
                  <div className="row" style={{ gap: "6px", flexWrap: "wrap" }}>
                    <span className="small muted" style={{ fontSize: "11px", fontWeight: 700 }}>
                      PRESETS:
                    </span>
                    {Object.entries(PRESETS).map(([key, val]) => (
                      <button
                        key={key}
                        type="button"
                        className="btn btn-secondary small"
                        style={{ padding: "3px 8px", fontSize: "11px" }}
                        onClick={() => loadPreset(key as keyof typeof PRESETS)}
                      >
                        {val.label.split(" (")[0]}
                      </button>
                    ))}
                  </div>
                </div>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1fr 140px",
                    gap: "12px",
                  }}
                >
                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      PAGE REPLACEMENT POLICY
                    </span>
                    <select
                      value={algorithm}
                      onChange={(e) => setAlgorithm(e.target.value as PageAlgorithm)}
                      style={{
                        padding: "8px 10px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        background: "var(--bg)",
                        fontWeight: 600,
                        fontSize: "13px",
                      }}
                    >
                      <option value="fifo">First-In, First-Out (FIFO)</option>
                      <option value="lru">Least Recently Used (LRU)</option>
                      <option value="optimal">Optimal Page Replacement (OPT / MIN)</option>
                    </select>
                  </label>

                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      PHYSICAL FRAMES (m)
                    </span>
                    <input
                      type="number"
                      min={1}
                      max={10}
                      value={frameCount}
                      onChange={(e) => setFrameCount(Math.max(1, parseInt(e.target.value, 10) || 1))}
                      style={{
                        padding: "8px 10px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        background: "var(--bg)",
                        fontSize: "13px",
                        fontFamily: "var(--font-mono, monospace)",
                      }}
                    />
                  </label>
                </div>

                {/* Reference String Input */}
                <label className="stack" style={{ gap: "4px" }}>
                  <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                    PAGE REFERENCE STRING (Comma or Space Separated)
                  </span>
                  <input
                    type="text"
                    value={refInput}
                    onChange={(e) => setRefInput(e.target.value)}
                    placeholder="e.g. 7, 0, 1, 2, 0, 3, 0, 4, 2, 3"
                    style={{
                      padding: "8px 12px",
                      borderRadius: "6px",
                      border: "1px solid var(--border)",
                      background: "var(--bg)",
                      fontFamily: "var(--font-mono, monospace)",
                      fontSize: "13px",
                    }}
                  />
                </label>

                <div className="row" style={{ justifyContent: "flex-end" }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={running}
                    onClick={runSimulation}
                    style={{ padding: "8px 18px", fontWeight: 700 }}
                  >
                    {running ? "Simulating..." : "Run Page Replacement ⚡"}
                  </button>
                </div>
              </div>

              {/* Memory Frame Allocation Grid (Textbook Matrix Style) */}
              {result && (
                <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <div className="eyebrow">PHYSICAL FRAME ALLOCATION MATRIX</div>
                      <div className="small muted">
                        Textbook-style frame snapshot at every page reference step.
                      </div>
                    </div>
                    {/* Active Step Badge */}
                    <div
                      style={{
                        fontFamily: "var(--font-mono, monospace)",
                        fontSize: "12px",
                        fontWeight: 700,
                        padding: "4px 8px",
                        background: "var(--bg)",
                        borderRadius: "4px",
                        border: "1px solid var(--border)",
                      }}
                    >
                      Step <strong style={{ color: "var(--accent)" }}>{currentStepIdx + 1}</strong> of{" "}
                      {result.final_state.steps.length}
                    </div>
                  </div>

                  {/* Horizontal Scrollable Matrix */}
                  <div style={{ overflowX: "auto", border: "1px solid var(--border)", borderRadius: "6px" }}>
                    <table style={{ width: "100%", borderCollapse: "collapse", textAlign: "center", fontSize: "12px" }}>
                      <thead>
                        {/* Reference String Row */}
                        <tr style={{ background: "var(--bg)", borderBottom: "2px solid var(--border)" }}>
                          <th style={{ padding: "8px 10px", textAlign: "left", width: "80px", fontWeight: 700 }}>
                            Ref Page
                          </th>
                          {result.final_state.steps.map((st, idx) => (
                            <th
                              key={idx}
                              style={{
                                padding: "8px 6px",
                                minWidth: "34px",
                                fontFamily: "var(--font-mono, monospace)",
                                fontWeight: 800,
                                fontSize: "14px",
                                background: idx === currentStepIdx ? "#FFFBEB" : "transparent",
                                color: idx === currentStepIdx ? "var(--accent)" : "var(--ink)",
                              }}
                            >
                              {st.page}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {/* Physical Frame Slots Rows */}
                        {Array.from({ length: frameCount }).map((_, fIdx) => (
                          <tr key={fIdx} style={{ borderBottom: "1px solid var(--border)" }}>
                            <td
                              style={{
                                padding: "6px 10px",
                                textAlign: "left",
                                fontWeight: 600,
                                background: "var(--bg)",
                                color: "var(--muted)",
                              }}
                            >
                              Frame {fIdx}
                            </td>
                            {result.final_state.steps.map((st, idx) => {
                              const pageInFrame = st.frames[fIdx];
                              const isCurrent = idx === currentStepIdx;
                              const isVictim = st.victim === pageInFrame && st.status === "FAULT";

                              return (
                                <td
                                  key={idx}
                                  style={{
                                    padding: "6px 4px",
                                    fontFamily: "var(--font-mono, monospace)",
                                    fontWeight: 700,
                                    fontSize: "13px",
                                    background: isCurrent
                                      ? "#FFFBEB"
                                      : pageInFrame !== undefined
                                      ? "var(--card)"
                                      : "transparent",
                                    color: isVictim ? "#DC2626" : "var(--ink)",
                                    borderRight: "1px solid var(--border)",
                                  }}
                                >
                                  {pageInFrame !== undefined ? pageInFrame : "—"}
                                </td>
                              );
                            })}
                          </tr>
                        ))}

                        {/* Hit / Fault Status Row */}
                        <tr style={{ background: "var(--bg)", borderTop: "2px solid var(--border)" }}>
                          <td style={{ padding: "8px 10px", textAlign: "left", fontWeight: 700 }}>
                            Outcome
                          </td>
                          {result.final_state.steps.map((st, idx) => {
                            const isHit = st.status === "HIT";
                            return (
                              <td
                                key={idx}
                                style={{
                                  padding: "6px 4px",
                                  fontWeight: 800,
                                  fontSize: "12px",
                                  background: idx === currentStepIdx ? "#FFFBEB" : "transparent",
                                  color: isHit ? "#10B981" : "#EF4444",
                                }}
                              >
                                {st.status}
                              </td>
                            );
                          })}
                        </tr>
                      </tbody>
                    </table>
                  </div>

                  {/* Standardized Simulation Playback Toolbar */}
                  <SimulationToolbar
                    currentStep={currentStepIdx}
                    totalSteps={totalSteps}
                    isPlaying={isPlaying}
                    onPlayPause={() => setIsPlaying(!isPlaying)}
                    onFirst={() => setCurrentStepIdx(0)}
                    onPrev={() => setCurrentStepIdx((prev) => Math.max(0, prev - 1))}
                    onNext={() => setCurrentStepIdx((prev) => Math.min(totalSteps, prev + 1))}
                    onLast={() => setCurrentStepIdx(totalSteps)}
                    onReset={() => {
                      setIsPlaying(false);
                      setCurrentStepIdx(0);
                    }}
                    speed={playbackSpeed}
                    onSpeedChange={setPlaybackSpeed}
                    onSeek={(s) => setCurrentStepIdx(s)}
                  />
                </div>
              )}
            </div>

            {/* Right 35%: Performance Metrics & Step Diagnostics */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Summary Performance Metrics */}
              {result && (
                <MetricsGrid
                  title="Paging Performance Metrics"
                  columns="1fr 1fr"
                  metrics={[
                    {
                      label: "Total Faults",
                      value: result.metrics.page_faults,
                      unit: `(${pct(result.metrics.fault_rate)})`,
                      formula: "Faults / Total Refs",
                      trend: result.metrics.fault_rate < 0.5 ? "good" : "bad",
                      highlight: true,
                    },
                    {
                      label: "Total Hits",
                      value: result.metrics.page_hits,
                      unit: `(${pct(result.metrics.hit_rate)})`,
                      formula: "Hits / Total Refs",
                      trend: result.metrics.hit_rate >= 0.5 ? "good" : "neutral",
                    },
                    {
                      label: "Frame Allocation",
                      value: result.metrics.frame_count,
                      unit: "frames",
                    },
                    {
                      label: "Total References",
                      value: result.metrics.reference_count,
                      unit: "pages",
                    },
                  ]}
                />
              )}

              {/* Active Step Diagnostic Inspector */}
              <div className="card stack" style={{ gap: "10px", padding: "16px" }}>
                <div className="eyebrow" style={{ color: "var(--accent)" }}>
                  STEP INSPECTOR (STEP {currentStepIdx + 1})
                </div>

                {activeStep ? (
                  <div className="stack" style={{ gap: "8px" }}>
                    <div
                      style={{
                        padding: "8px 12px",
                        borderRadius: "6px",
                        background: activeStep.status === "HIT" ? "#ECFDF5" : "#FEF2F2",
                        border: activeStep.status === "HIT" ? "1px solid #A7F3D0" : "1px solid #FECACA",
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                      }}
                    >
                      <span style={{ fontWeight: 700, fontSize: "13px" }}>
                        Referencing Page: <strong>{activeStep.page}</strong>
                      </span>
                      <span
                        className="badge"
                        style={{
                          background: activeStep.status === "HIT" ? "#10B981" : "#EF4444",
                          color: "#FFF",
                          fontWeight: 800,
                        }}
                      >
                        {activeStep.status === "HIT" ? "PAGE HIT ✓" : "PAGE FAULT ✕"}
                      </span>
                    </div>

                    <div style={{ padding: "8px 10px", background: "var(--bg)", borderRadius: "4px", border: "1px solid var(--border)", fontSize: "12px" }}>
                      <div className="small muted">RESIDENT PHYSICAL FRAMES:</div>
                      <div style={{ fontWeight: 700, fontFamily: "var(--font-mono, monospace)", marginTop: "4px" }}>
                        [{activeStep.frames.join(", ")}]
                      </div>
                    </div>

                    {activeStep.victim !== null && activeStep.victim !== undefined && (
                      <div style={{ padding: "8px 10px", background: "#FEF2F2", borderRadius: "4px", border: "1px solid #FECACA", fontSize: "12px" }}>
                        <div className="small muted" style={{ color: "#991B1B", fontWeight: 700 }}>
                          EVICTED VICTIM PAGE:
                        </div>
                        <div style={{ fontWeight: 800, color: "#DC2626", marginTop: "2px" }}>
                          Page {activeStep.victim} replaced to accommodate Page {activeStep.page}
                        </div>
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="small muted">Run simulation to inspect active step.</div>
                )}
              </div>

              {/* Belady's Anomaly Information Card */}
              <div
                className="card stack"
                style={{
                  gap: "8px",
                  padding: "16px",
                  background: "#FFFBEB",
                  borderColor: "#FCD34D",
                }}
              >
                <div className="eyebrow" style={{ color: "#92400E" }}>
                  BELADY'S ANOMALY CHECK
                </div>
                <p className="small muted" style={{ margin: 0, lineHeight: "1.5" }}>
                  {algorithm === "fifo"
                    ? "⚠️ FIFO is vulnerable to Belady's Anomaly! For reference string [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3 frames yield 9 faults while 4 frames yield 10 faults."
                    : "✓ LRU and Optimal are provably stack algorithms. Increasing frame count will never increase page faults."}
                </p>
              </div>

              {/* Algorithm Profile Card */}
              <div className="card stack" style={{ gap: "8px", padding: "16px" }}>
                <div className="eyebrow">ALGORITHM PROFILE</div>
                <div style={{ fontSize: "14px", fontWeight: 700 }}>
                  {algorithm === "fifo" && "First-In, First-Out (FIFO)"}
                  {algorithm === "lru" && "Least Recently Used (LRU)"}
                  {algorithm === "optimal" && "Optimal Replacement (OPT)"}
                </div>
                <p className="small muted" style={{ margin: 0, lineHeight: "1.5" }}>
                  {algorithm === "fifo" &&
                    "Replaces the oldest page in physical memory. Simple queue implementation; subject to Belady's Anomaly."}
                  {algorithm === "lru" &&
                    "Replaces the page that has not been referenced for the longest period. High performance; requires hardware timestamp or stack support."}
                  {algorithm === "optimal" &&
                    "Replaces the page that will not be accessed for the longest time in the future. Unachievable in real OS; serves as theoretical upper bound."}
                </p>
                <div style={{ marginTop: "6px" }}>
                  <Link
                    to="/syllabus/page-replacement"
                    className="small"
                    style={{ color: "var(--accent)", fontWeight: 700, textDecoration: "none" }}
                  >
                    📖 Read full theoretical derivation →
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: THEORY & FLOWCHART */}
      {activeTab === "theory" && (
        <TheoryFlowchartPanel
          aim="To analyze and evaluate Virtual Memory Page Replacement algorithms (FIFO, LRU, Optimal) by tracking page faults, hit ratios, and investigating Belady's Anomaly."
          prerequisites={[
            "Paging concept and Page Table mechanics",
            "Page Fault trap handling sequence",
            "Dirty/Modify bit and swap space transfer",
          ]}
          algorithmDescription="When a CPU reference causes a Page Fault (valid-invalid bit is 0), the OS locates the desired page in secondary storage. If physical frames are fully occupied, a page-replacement algorithm selects a victim frame to swap out."
          pseudocode={`// Page Replacement Event Handling
function access_page(page_number):
    if page_number in resident_frames:
        hit_count++
        update_lru_timestamp(page_number)
    else:
        page_fault_count++
        if resident_frames.size < m:
            resident_frames.add(page_number)
        else:
            victim = select_victim(policy) // FIFO, LRU, or OPT
            if victim.is_dirty:
                flush_to_disk(victim)
            resident_frames.replace(victim, page_number)
        update_page_table()`}
          flowchartMermaid={PAGE_FLOWCHART}
          formulas={[
            {
              name: "Page Fault Rate (p)",
              formula: "p = Total Page Faults / Total Page References",
              note: "Desired target in real operating systems is p < 0.00001.",
            },
            {
              name: "Effective Access Time (EAT)",
              formula: "EAT = (1 − p) × Memory_Access_Time + p × Page_Fault_Service_Time",
              note: "Because Page Fault Service Time involves disk I/O (~8-10 ms), even tiny fault rates severely degrade memory speed.",
            },
            {
              name: "Stack Property (LRU & OPT)",
              formula: "B(t, m) ⊆ B(t, m + 1)",
              note: "Pages in m frames are always a subset of pages in m+1 frames.",
            },
          ]}
          pitfalls={[
            "Do not confuse frame count with page count: m is the number of physical frame slots in RAM.",
            "In FIFO, when a page hit occurs, the queue order DOES NOT CHANGE. In LRU, a page hit moves that page to the most recent position.",
            "Optimal replacement looks AHEAD into the future reference string; LRU looks BEHIND into the past.",
          ]}
          complexity={{
            time: "O(n × m)",
            space: "O(m)",
            preemptive: true,
          }}
        />
      )}

      {/* TAB 3: STEP-BY-STEP EXECUTION TRACE */}
      {activeTab === "steptrace" && result && (
        <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
          <div className="eyebrow">DISCRETE STEP-BY-STEP PAGING TRACE ({result.final_state.steps.length} Steps)</div>
          <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
              <thead>
                <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                  <th style={{ padding: "8px 12px" }}>Step #</th>
                  <th style={{ padding: "8px 12px" }}>Reference</th>
                  <th style={{ padding: "8px 12px" }}>Outcome</th>
                  <th style={{ padding: "8px 12px" }}>Resident Frames</th>
                  <th style={{ padding: "8px 12px" }}>Victim Evicted</th>
                </tr>
              </thead>
              <tbody>
                {result.final_state.steps.map((st, idx) => (
                  <tr
                    key={idx}
                    style={{
                      borderBottom: "1px solid var(--border)",
                      background: idx === currentStepIdx ? "#FFFBEB" : "transparent",
                    }}
                  >
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      #{idx + 1}
                    </td>
                    <td style={{ padding: "8px 12px", fontWeight: 700, fontFamily: "var(--font-mono, monospace)" }}>
                      Page {st.page}
                    </td>
                    <td style={{ padding: "8px 12px" }}>
                      <span
                        className="badge small"
                        style={{
                          background: st.status === "HIT" ? "#D1FAE5" : "#FEE2E2",
                          color: st.status === "HIT" ? "#065F46" : "#991B1B",
                          fontWeight: 700,
                        }}
                      >
                        {st.status}
                      </span>
                    </td>
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      [{st.frames.join(", ")}]
                    </td>
                    <td style={{ padding: "8px 12px", color: st.victim !== null ? "#EF4444" : "var(--muted)" }}>
                      {st.victim !== null && st.victim !== undefined ? `Evicted Page ${st.victim}` : "None"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 4: REVIEW & VIVA QUESTIONS */}
      {activeTab === "review" && (
        <ReviewQuestionsCard
          title="PAGE REPLACEMENT VIVA & UNIVERSITY EXAM REVIEW QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
