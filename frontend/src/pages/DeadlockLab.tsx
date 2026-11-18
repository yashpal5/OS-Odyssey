import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  LabHeader,
  LabTabs,
  MetricsGrid,
  ReviewQuestionsCard,
  TheoryFlowchartPanel,
} from "../components/lab";
import { api, ApiError } from "../lib/api";
import type { DeadlockDetectionResult, DeadlockSafetyResult } from "../lib/types";

const BANKER_PRESET = {
  process_ids: ["P0", "P1", "P2", "P3", "P4"],
  resource_types: ["A", "B", "C"],
  available: [3, 3, 2],
  allocation: [
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2],
  ],
  maximum: [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3],
  ],
};

const DETECTION_PRESET = {
  process_ids: ["P0", "P1", "P2"],
  resource_types: ["A", "B"],
  available: [0, 0],
  allocation: [
    [0, 1],
    [1, 0],
    [0, 1],
  ],
  request: [
    [1, 0],
    [0, 1],
    [1, 0],
  ],
};

const BANKER_FLOWCHART = `flowchart TD
    Init["Initialize:<br/>Work = Available<br/>Finish[i] = false for all i"] --> Find{"Find process P_i such that:<br/>Finish[i] == false AND<br/>Need[i] <= Work"}
    Find -- "P_i exists" --> Grant["Simulate Execution of P_i:<br/>Work = Work + Allocation[i]<br/>Finish[i] = true<br/>Append P_i to Safe Sequence"]
    Grant --> Find
    Find -- "No such P_i exists" --> Check{"Is Finish[i] == true for ALL i?"}
    Check -- Yes --> Safe["SAFE STATE<br/>System is in a Safe State.<br/>Safe sequence guaranteed."]
    Check -- No --> Unsafe["UNSAFE STATE<br/>System is in an Unsafe State.<br/>Potential for Deadlock!"]
`;

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "What are the four necessary Coffman conditions required for a Deadlock to occur?",
    type: "conceptual" as const,
    modelAnswer:
      "1. Mutual Exclusion: At least one resource must be held in a non-shareable mode.\n2. Hold and Wait: A process holds at least one resource while waiting to acquire additional resources held by others.\n3. No Preemption: Resources cannot be forcibly seized; they are released only voluntarily by the holding process.\n4. Circular Wait: A closed loop chain of processes exists where each holds a resource requested by the next.",
    keyTalkingPoints: [
      "Deadlock requires ALL FOUR conditions to hold simultaneously.",
      "Deadlock Prevention works by invalidating at least one of these four conditions.",
    ],
  },
  {
    id: "q2",
    question: "Is an 'Unsafe State' identical to a 'Deadlock'?",
    type: "viva" as const,
    modelAnswer:
      "No! An unsafe state is not necessarily deadlocked. It simply means the operating system cannot guarantee avoiding a deadlock if all processes simultaneously demand their maximum stated claims. Deadlock is a strict subset of unsafe states.",
    keyTalkingPoints: [
      "Safe State: A safe sequence exists that allows all processes to finish without deadlock.",
      "Unsafe State: No guaranteed safe sequence exists, but deadlock only occurs if processes actually exercise their max claims simultaneously.",
    ],
  },
  {
    id: "q3",
    question: "What is the difference between Banker's Algorithm (Avoidance) and Deadlock Detection?",
    type: "viva" as const,
    modelAnswer:
      "Avoidance uses the maximum declared claim (Need = Max − Allocation) and preemptively denies resource allocations that would lead to an unsafe state. Detection does not enforce maximum claims; it examines current outstanding Requests to discover deadlocks post-facto and initiates recovery (such as process termination or resource preemption).",
    keyTalkingPoints: [
      "Avoidance: Conservative, requires advance knowledge of maximum claims, zero deadlock risk.",
      "Detection: Reactive, allows maximum resource utilization, requires periodic algorithm runs and recovery mechanisms.",
    ],
  },
  {
    id: "q4",
    question: "How does the Resource-Request Algorithm in Banker's Algorithm decide whether to grant a request?",
    type: "numerical" as const,
    modelAnswer:
      "If Request_i <= Need_i AND Request_i <= Available: The OS pretends to allocate resources (Available = Available − Request_i, Allocation_i = Allocation_i + Request_i, Need_i = Need_i − Request_i). The Safety Algorithm is run on the resulting state. If safe -> Grant request; If unsafe -> Process must wait.",
    keyTalkingPoints: [
      "Two preliminary bounds checks: Request <= Need, and Request <= Available.",
      "Speculative allocation rollback if state is unsafe.",
    ],
  },
];

export const DeadlockLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("banker");

  // State for Banker's
  const [bankerPids] = useState<string[]>(BANKER_PRESET.process_ids);
  const [bankerRtypes] = useState<string[]>(BANKER_PRESET.resource_types);
  const [bankerAvail, setBankerAvail] = useState<number[]>(BANKER_PRESET.available);
  const [bankerAlloc, setBankerAlloc] = useState<number[][]>(BANKER_PRESET.allocation);
  const [bankerMax, setBankerMax] = useState<number[][]>(BANKER_PRESET.maximum);

  // State for Detection
  const [detectPids] = useState<string[]>(DETECTION_PRESET.process_ids);
  const [detectRtypes] = useState<string[]>(DETECTION_PRESET.resource_types);
  const [detectAvail] = useState<number[]>(DETECTION_PRESET.available);
  const [detectAlloc] = useState<number[][]>(DETECTION_PRESET.allocation);
  const [detectReq] = useState<number[][]>(DETECTION_PRESET.request);

  const [running, setRunning] = useState(false);
  const [safetyResult, setSafetyResult] = useState<DeadlockSafetyResult | null>(null);
  const [detectResult, setDetectResult] = useState<DeadlockDetectionResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const runBankers = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runDeadlockSafety({
        process_ids: bankerPids,
        resource_types: bankerRtypes,
        available: bankerAvail,
        allocation: bankerAlloc,
        maximum: bankerMax,
      });
      setSafetyResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  const runDetection = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runDeadlockDetection({
        process_ids: detectPids,
        resource_types: detectRtypes,
        available: detectAvail,
        allocation: detectAlloc,
        request: detectReq,
      });
      setDetectResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  useEffect(() => {
    if (activeTab === "banker") runBankers();
    else if (activeTab === "detection") runDetection();
  }, [activeTab]);

  const handleBankerAllocChange = (pIdx: number, rIdx: number, val: string) => {
    const num = Math.max(0, parseInt(val, 10) || 0);
    const updated = bankerAlloc.map((row, i) =>
      i === pIdx ? row.map((cell, j) => (j === rIdx ? num : cell)) : row
    );
    setBankerAlloc(updated);
  };

  const handleBankerMaxChange = (pIdx: number, rIdx: number, val: string) => {
    const num = Math.max(0, parseInt(val, 10) || 0);
    const updated = bankerMax.map((row, i) =>
      i === pIdx ? row.map((cell, j) => (j === rIdx ? num : cell)) : row
    );
    setBankerMax(updated);
  };

  const handleBankerAvailChange = (rIdx: number, val: string) => {
    const num = Math.max(0, parseInt(val, 10) || 0);
    const updated = bankerAvail.map((cell, j) => (j === rIdx ? num : cell));
    setBankerAvail(updated);
  };

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 04"
        category="DEADLOCKS"
        title="Deadlock Avoidance & Detection Workbench"
        description="Simulate Dijkstra's Banker's Algorithm for deadlock avoidance, calculate dynamic Need matrices, verify system safety sequences, and run Deadlock Detection algorithms."
        theoryLessonId="bankers-algorithm"
        theoryLessonTitle="Banker's Algorithm"
        learningObjectives={[
          "Banker's Safety Algorithm Execution",
          "Dynamic Need Matrix Computation (Need = Max − Allocation)",
          "Safe Sequence vs Deadlock-Prone Unsafe State",
          "Deadlock Detection on Resource Allocation Graphs",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "banker", label: "Banker's Safety Algorithm", icon: "🛡️" },
          { id: "detection", label: "Deadlock Detection Algorithm", icon: "🔍" },
          { id: "theory", label: "Theory & Flowchart", icon: "📖" },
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

      {/* TAB 1: BANKER'S SAFETY ALGORITHM */}
      {activeTab === "banker" && (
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
            {/* Left 65%: Matrices Workbench */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Available Vector & Trigger Bar */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <div className="eyebrow">SYSTEM RESOURCE POOL & AVAILABLE VECTOR</div>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={running}
                    onClick={runBankers}
                    style={{ padding: "8px 18px", fontWeight: 700 }}
                  >
                    {running ? "Evaluating..." : "Check Safety Sequence ⚡"}
                  </button>
                </div>

                {/* Available Vector Inputs */}
                <div className="row" style={{ gap: "12px", alignItems: "center", flexWrap: "wrap" }}>
                  <span className="small muted" style={{ fontWeight: 700 }}>
                    Available Vector (Work):
                  </span>
                  {bankerRtypes.map((rtype, rIdx) => (
                    <div
                      key={rIdx}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "6px",
                        background: "var(--bg)",
                        padding: "4px 8px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                      }}
                    >
                      <span style={{ fontWeight: 700, fontSize: "13px" }}>{rtype}:</span>
                      <input
                        type="number"
                        min={0}
                        value={bankerAvail[rIdx]}
                        onChange={(e) => handleBankerAvailChange(rIdx, e.target.value)}
                        style={{
                          width: "50px",
                          padding: "3px 6px",
                          fontSize: "13px",
                          fontFamily: "var(--font-mono, monospace)",
                          fontWeight: 700,
                        }}
                      />
                    </div>
                  ))}
                </div>
              </div>

              {/* Matrices Grid: Allocation, Maximum, and Need */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="eyebrow">RESOURCE ALLOCATION & MAXIMUM CLAIM MATRICES</div>

                <div style={{ overflowX: "auto" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px", textAlign: "center" }}>
                    <thead>
                      <tr style={{ background: "var(--bg)", borderBottom: "2px solid var(--border)" }}>
                        <th style={{ padding: "8px 10px", textAlign: "left" }}>Process</th>
                        <th colSpan={bankerRtypes.length} style={{ padding: "8px 10px", borderRight: "2px solid var(--border)" }}>
                          Allocation Matrix
                        </th>
                        <th colSpan={bankerRtypes.length} style={{ padding: "8px 10px", borderRight: "2px solid var(--border)" }}>
                          Maximum Matrix
                        </th>
                        <th colSpan={bankerRtypes.length} style={{ padding: "8px 10px", background: "#EFF6FF", color: "#1E40AF" }}>
                          Need Matrix (Max − Alloc)
                        </th>
                      </tr>
                      <tr style={{ background: "var(--bg)", borderBottom: "1px solid var(--border)", fontSize: "11px" }}>
                        <th style={{ padding: "4px 8px" }}></th>
                        {/* Alloc headers */}
                        {bankerRtypes.map((r, i) => (
                          <th key={`a-${i}`} style={{ padding: "4px 6px", borderRight: i === bankerRtypes.length - 1 ? "2px solid var(--border)" : "none" }}>
                            {r}
                          </th>
                        ))}
                        {/* Max headers */}
                        {bankerRtypes.map((r, i) => (
                          <th key={`m-${i}`} style={{ padding: "4px 6px", borderRight: i === bankerRtypes.length - 1 ? "2px solid var(--border)" : "none" }}>
                            {r}
                          </th>
                        ))}
                        {/* Need headers */}
                        {bankerRtypes.map((r, i) => (
                          <th key={`n-${i}`} style={{ padding: "4px 6px", background: "#EFF6FF" }}>
                            {r}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {bankerPids.map((pid, pIdx) => {
                        return (
                          <tr key={pIdx} style={{ borderBottom: "1px solid var(--border)" }}>
                            <td style={{ padding: "6px 10px", textAlign: "left", fontWeight: 700 }}>
                              {pid}
                            </td>
                            {/* Alloc inputs */}
                            {bankerAlloc[pIdx].map((val, rIdx) => (
                              <td key={`ai-${rIdx}`} style={{ padding: "4px", borderRight: rIdx === bankerRtypes.length - 1 ? "2px solid var(--border)" : "none" }}>
                                <input
                                  type="number"
                                  min={0}
                                  value={val}
                                  onChange={(e) => handleBankerAllocChange(pIdx, rIdx, e.target.value)}
                                  style={{ width: "42px", padding: "2px", textAlign: "center", fontSize: "11px", fontFamily: "var(--font-mono, monospace)" }}
                                />
                              </td>
                            ))}
                            {/* Max inputs */}
                            {bankerMax[pIdx].map((val, rIdx) => (
                              <td key={`mi-${rIdx}`} style={{ padding: "4px", borderRight: rIdx === bankerRtypes.length - 1 ? "2px solid var(--border)" : "none" }}>
                                <input
                                  type="number"
                                  min={0}
                                  value={val}
                                  onChange={(e) => handleBankerMaxChange(pIdx, rIdx, e.target.value)}
                                  style={{ width: "42px", padding: "2px", textAlign: "center", fontSize: "11px", fontFamily: "var(--font-mono, monospace)" }}
                                />
                              </td>
                            ))}
                            {/* Computed Need */}
                            {bankerRtypes.map((_, rIdx) => {
                              const allocVal = bankerAlloc[pIdx][rIdx];
                              const maxVal = bankerMax[pIdx][rIdx];
                              const needVal = Math.max(0, maxVal - allocVal);
                              return (
                                <td
                                  key={`ni-${rIdx}`}
                                  style={{
                                    padding: "6px 8px",
                                    fontFamily: "var(--font-mono, monospace)",
                                    fontWeight: 700,
                                    color: "#1E3A8A",
                                    background: "#F8FAFC",
                                  }}
                                >
                                  {needVal}
                                </td>
                              );
                            })}
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Safety Sequence Result Banner & Chain */}
              {safetyResult && (
                <div
                  className="card stack"
                  style={{
                    gap: "14px",
                    padding: "20px",
                    background: safetyResult.final_state.is_safe ? "#ECFDF5" : "#FEF2F2",
                    borderColor: safetyResult.final_state.is_safe ? "#34D399" : "#F87171",
                  }}
                >
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <div className="eyebrow" style={{ color: "var(--ink)" }}>
                        SAFETY ALGORITHM EVALUATION RESULT
                      </div>
                      <div style={{ fontSize: "20px", fontWeight: 800, marginTop: "2px" }}>
                        {safetyResult.final_state.is_safe
                          ? "✓ SYSTEM IS IN A SAFE STATE"
                          : "✕ SYSTEM IS IN AN UNSAFE STATE"}
                      </div>
                    </div>
                    <span
                      className="badge"
                      style={{
                        background: safetyResult.final_state.is_safe ? "#10B981" : "#EF4444",
                        color: "#FFF",
                        fontWeight: 800,
                        padding: "6px 12px",
                      }}
                    >
                      {safetyResult.final_state.is_safe ? "DEADLOCK-FREE" : "POTENTIAL DEADLOCK"}
                    </span>
                  </div>

                  {safetyResult.final_state.is_safe ? (
                    <div>
                      <div className="small muted" style={{ fontWeight: 700, marginBottom: "8px" }}>
                        GUARANTEED SAFE EXECUTION SEQUENCE:
                      </div>
                      <div className="row" style={{ gap: "8px", alignItems: "center", flexWrap: "wrap" }}>
                        {safetyResult.final_state.safe_sequence.map((pid, sIdx) => (
                          <React.Fragment key={sIdx}>
                            <div
                              style={{
                                background: "#FFFFFF",
                                border: "2px solid #10B981",
                                padding: "8px 16px",
                                borderRadius: "6px",
                                fontWeight: 800,
                                fontSize: "15px",
                                color: "#065F46",
                                boxShadow: "0 1px 3px rgba(0,0,0,0.05)",
                              }}
                            >
                              {pid}
                            </div>
                            {sIdx < safetyResult.final_state.safe_sequence.length - 1 && (
                              <span style={{ fontSize: "16px", fontWeight: 800, color: "#059669" }}>→</span>
                            )}
                          </React.Fragment>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <div style={{ fontSize: "13px", lineHeight: "1.6", color: "#991B1B" }}>
                      No sequence exists where all processes can acquire their maximum declared resources and
                      complete. The system has entered an unsafe state and cannot guarantee deadlock avoidance.
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Right 35%: Metrics & Theoretical Context */}
            <div className="stack" style={{ gap: "16px" }}>
              {safetyResult && (
                <MetricsGrid
                  title="System Deadlock Metrics"
                  columns="1fr 1fr"
                  metrics={[
                    {
                      label: "System Status",
                      value: safetyResult.final_state.is_safe ? "SAFE" : "UNSAFE",
                      trend: safetyResult.final_state.is_safe ? "good" : "bad",
                      highlight: true,
                    },
                    {
                      label: "Safe Sequence",
                      value: `${safetyResult.final_state.safe_sequence.length} / ${bankerPids.length}`,
                      unit: "processes",
                      trend: safetyResult.final_state.safe_sequence.length === bankerPids.length ? "good" : "bad",
                    },
                    {
                      label: "Resource Types",
                      value: bankerRtypes.length,
                      unit: "types",
                    },
                    {
                      label: "Evaluation Steps",
                      value: safetyResult.final_state.step_trace?.length ?? 0,
                      unit: "passes",
                    },
                  ]}
                />
              )}

              {/* Banker's Safety Conditions Profile Card */}
              <div className="card stack" style={{ gap: "10px", padding: "16px" }}>
                <div className="eyebrow">BANKER'S SAFETY CRITERIA</div>
                <div style={{ fontSize: "13px", lineHeight: "1.6" }}>
                  <p style={{ margin: "0 0 6px 0", fontWeight: 600 }}>Algorithm Invariants:</p>
                  <ol style={{ margin: 0, paddingLeft: "18px", fontSize: "12px", color: "var(--muted)" }}>
                    <li style={{ marginBottom: "4px" }}>
                      <strong>Need[i] ≤ Work</strong>: Process P<sub>i</sub> can only run if its maximum potential demand does not exceed currently free instances.
                    </li>
                    <li style={{ marginBottom: "4px" }}>
                      <strong>Work = Work + Allocation[i]</strong>: When P<sub>i</sub> finishes, all of its held resources are released back into the available pool.
                    </li>
                    <li>
                      <strong>Finish[i] = true</strong>: Repeated until all processes complete.
                    </li>
                  </ol>
                </div>
                <div style={{ marginTop: "6px" }}>
                  <Link
                    to="/syllabus/bankers-algorithm"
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

      {/* TAB 2: DEADLOCK DETECTION */}
      {activeTab === "detection" && (
        <div className="stack" style={{ gap: "20px" }}>
          <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <div className="eyebrow">DEADLOCK DETECTION ENGINE</div>
                <div className="small muted">
                  Applies cycle detection and reduction to find active deadlocked processes.
                </div>
              </div>
              <button
                type="button"
                className="btn btn-primary"
                disabled={running}
                onClick={runDetection}
                style={{ padding: "8px 18px", fontWeight: 700 }}
              >
                {running ? "Scanning..." : "Scan for Deadlocks ⚡"}
              </button>
            </div>

            {detectResult && (
              <div
                style={{
                  padding: "16px",
                  borderRadius: "6px",
                  background: detectResult.final_state.is_deadlocked ? "#FEF2F2" : "#ECFDF5",
                  border: detectResult.final_state.is_deadlocked ? "1px solid #FCA5A5" : "1px solid #86EFAC",
                }}
              >
                <div style={{ fontWeight: 800, fontSize: "16px", marginBottom: "4px" }}>
                  {detectResult.final_state.is_deadlocked
                    ? `⚠️ DEADLOCK DETECTED! (${detectResult.final_state.deadlocked_processes.length} Deadlocked Processes)`
                    : "✓ NO DEADLOCK DETECTED (All processes can complete)"}
                </div>
                {detectResult.final_state.is_deadlocked && (
                  <div className="small" style={{ color: "#991B1B", fontWeight: 600 }}>
                    Deadlocked set: {detectResult.final_state.deadlocked_processes.join(", ")}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 3: THEORY & FLOWCHART */}
      {activeTab === "theory" && (
        <TheoryFlowchartPanel
          aim="To study, implement, and analyze Deadlock Avoidance using Dijkstra's Banker's Algorithm and compare it against Deadlock Detection algorithms."
          prerequisites={[
            "Resource Allocation Graph (RAG) definitions",
            "Coffman's four necessary deadlock conditions",
            "Safe state vs Unsafe state definitions",
          ]}
          algorithmDescription="Banker's Algorithm tests for safety by simulating the allocation of predetermined maximum possible amounts of all resources, and then makes an 's-state' check to test for possible activities, before deciding whether allocation should be allowed to continue."
          pseudocode={`// Banker's Safety Algorithm
Work = Available;
Finish[i] = false for all i;

while (there exists process P_i such that Finish[i] == false and Need[i] <= Work) {
    Work = Work + Allocation[i];
    Finish[i] = true;
    safe_sequence.add(P_i);
}

if (Finish[i] == true for all i) {
    return SAFE_STATE(safe_sequence);
} else {
    return UNSAFE_STATE();
}`}
          flowchartMermaid={BANKER_FLOWCHART}
          formulas={[
            {
              name: "Need Matrix Formula",
              formula: "Need[i][j] = Max[i][j] − Allocation[i][j]",
              note: "Remaining resources process i may request to complete.",
            },
            {
              name: "Safety Condition Test",
              formula: "Need[i] ≤ Work",
              note: "Process can only finish if its maximum remaining need is currently available.",
            },
            {
              name: "Deadlock-Free Lower Bound",
              formula: "Total Resources (R) ≥ Σ (Max_i − 1) + 1",
              note: "Guarantees system can never deadlock for single resource type.",
            },
          ]}
          pitfalls={[
            "An unsafe state is NOT synonymous with deadlock. Deadlock cannot occur in a safe state, but an unsafe state merely indicates potential for deadlock.",
            "Always verify that Allocation does not exceed Max: Allocation[i][j] ≤ Max[i][j].",
            "In university numericals, if multiple processes qualify with Need ≤ Work, any of them may be selected; multiple valid safe sequences often exist.",
          ]}
          complexity={{
            time: "O(m × n²)",
            space: "O(m × n)",
            preemptive: false,
          }}
        />
      )}

      {/* TAB 4: REVIEW & VIVA QUESTIONS */}
      {activeTab === "review" && (
        <ReviewQuestionsCard
          title="DEADLOCK & BANKER'S ALGORITHM VIVA QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
