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
import type { SyncResult, SyncScenario, SyncScheduleMode } from "../lib/types";

const PRESETS = {
  lost_update: {
    label: "Lost Update Race (2 Threads, Preemptive)",
    scenario: "race_condition" as SyncScenario,
    threads: 2,
    iterations: 2,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 3,
    invertLocks: false,
  },
  cooperative_clean: {
    label: "Cooperative Execution (No Race, Clean)",
    scenario: "race_condition" as SyncScenario,
    threads: 2,
    iterations: 2,
    scheduleMode: "cooperative" as SyncScheduleMode,
    bufferSize: 3,
    invertLocks: false,
  },
  mutex_protected: {
    label: "Mutex Protected Counter (Mutual Exclusion)",
    scenario: "mutex_counter" as SyncScenario,
    threads: 3,
    iterations: 2,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 3,
    invertLocks: false,
  },
  bounded_buffer_normal: {
    label: "Producer-Consumer Bounded Buffer",
    scenario: "bounded_buffer" as SyncScenario,
    threads: 4,
    iterations: 2,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 2,
    invertLocks: false,
  },
  deadlock_inverted: {
    label: "Deadlock Pitfall (Inverted Mutex/Semaphore)",
    scenario: "bounded_buffer" as SyncScenario,
    threads: 2,
    iterations: 3,
    scheduleMode: "preemptive" as SyncScheduleMode,
    bufferSize: 2,
    invertLocks: true,
  },
};

const SYNC_FLOWCHART = `flowchart TD
    subgraph Wait["wait(Semaphore S) / P(S)"]
        W1["S = S - 1"] --> W2{"S < 0?"}
        W2 -- Yes --> W3["Block calling thread;<br/>place in semaphore waiting queue"]
        W2 -- No --> W4["Continue into Critical Section"]
    end

    subgraph Signal["signal(Semaphore S) / V(S)"]
        S1["S = S + 1"] --> S2{"S <= 0?"}
        S2 -- Yes --> S3["Remove a waiting thread from queue;<br/>transition thread to READY"]
        S2 -- No --> S4["No threads waiting; Continue"]
    end
`;

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "What is a Race Condition, and why does 'count++' cause it?",
    type: "conceptual" as const,
    modelAnswer:
      "A race condition occurs when multiple threads concurrently access and modify shared data, and the final outcome depends on the non-deterministic order of thread execution. 'count++' is not atomic on the CPU; it expands into 3 machine instructions: (1) load memory into register, (2) increment register, (3) store register back to memory. A preemptive context switch between these instructions causes lost updates.",
    keyTalkingPoints: [
      "Atomicity violation in machine instructions.",
      "Requires hardware atomic instructions (Test-and-Set, Compare-and-Swap) or OS synchronization primitives.",
    ],
  },
  {
    id: "q2",
    question: "In the Producer-Consumer problem with a bounded buffer, why must wait(empty) precede wait(mutex)?",
    type: "viva" as const,
    modelAnswer:
      "If a producer calls wait(mutex) first and locks the buffer when it is full, it then attempts wait(empty) and blocks. The consumer needs mutex to consume an item and create empty space, but is blocked waiting for mutex. Both become permanently deadlocked!",
    keyTalkingPoints: [
      "Lock hierarchy: Semaphore for resource counting first, Mutex for mutual exclusion second.",
      "Inverting lock orders causes fatal hold-and-wait deadlock.",
    ],
  },
  {
    id: "q3",
    question: "What are the three mandatory criteria that any valid solution to the Critical Section problem must satisfy?",
    type: "viva" as const,
    modelAnswer:
      "1. Mutual Exclusion: If thread T_i is executing in its critical section, no other threads may execute in their critical sections.\n2. Progress: If no thread is executing in its critical section and some wish to enter, only those threads not in their remainder section can participate in the decision, and selection cannot be postponed indefinitely.\n3. Bounded Waiting: A bound must exist on the number of times other threads are allowed to enter their critical sections after a thread has requested entry, before that request is granted.",
    keyTalkingPoints: [
      "Mutual Exclusion prevents data corruption.",
      "Progress prevents livelock and deadlock.",
      "Bounded Waiting prevents starvation.",
    ],
  },
  {
    id: "q4",
    question: "Distinguish between a Counting Semaphore and a Binary Semaphore.",
    type: "conceptual" as const,
    modelAnswer:
      "A Binary Semaphore has an integer value restricted to 0 and 1, functioning identically to a mutex lock for mutual exclusion. A Counting Semaphore has an unrestricted non-negative integer value, used to manage access to a resource pool with multiple identical units.",
    keyTalkingPoints: [
      "Binary semaphore: 0 = locked, 1 = free.",
      "Counting semaphore: initialized to available resource count N; drops negative to represent queue depth.",
    ],
  },
];

export const SynchronizationLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("simulator");
  const [scenario, setScenario] = useState<SyncScenario>("race_condition");
  const [threads, setThreads] = useState<number>(2);
  const [iterations, setIterations] = useState<number>(2);
  const [scheduleMode, setScheduleMode] = useState<SyncScheduleMode>("preemptive");
  const [bufferSize, setBufferSize] = useState<number>(3);
  const [invertLocks, setInvertLocks] = useState<boolean>(false);

  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<SyncResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const applyPreset = (key: keyof typeof PRESETS) => {
    const p = PRESETS[key];
    setScenario(p.scenario);
    setThreads(p.threads);
    setIterations(p.iterations);
    setScheduleMode(p.scheduleMode);
    setBufferSize(p.bufferSize);
    setInvertLocks(p.invertLocks);
  };

  const runSimulation = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runSynchronization({
        scenario,
        threads,
        iterations,
        schedule_mode: scheduleMode,
        buffer_size: scenario === "bounded_buffer" ? bufferSize : undefined,
        invert_buffer_locks: scenario === "bounded_buffer" ? invertLocks : undefined,
      });
      setResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "UNKNOWN", String(e)));
    } finally {
      setRunning(false);
    }
  };

  useEffect(() => {
    runSimulation();
  }, [scenario, scheduleMode, invertLocks]);

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 06"
        category="CONCURRENCY & SYNCHRONIZATION"
        title="Process Synchronization & Race Condition Workbench"
        description="Explore controlled thread interleavings, reproduce non-deterministic lost update race conditions, inspect Semaphore and Mutex locks, and test Producer-Consumer bounded buffers."
        theoryLessonId="semaphores"
        theoryLessonTitle="Semaphores & Classical IPC Problems"
        learningObjectives={[
          "Critical Section Requirements: Mutual Exclusion, Progress, Bounded Waiting",
          "Lost Update Race Condition Reproduction",
          "Producer-Consumer Bounded Buffer with Counting Semaphores",
          "Deadlock Detection Caused by Inverted Semaphore Acquisition",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "simulator", label: "Concurrency Workbench & Interleavings", icon: "⚙️" },
          { id: "theory", label: "Theory & Flowchart", icon: "📖" },
          { id: "steptrace", label: "Thread Execution Trace", icon: "🔍", badge: result?.events.length },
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

      {/* TAB 1: SIMULATOR & INTERLEAVINGS */}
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
            {/* Left 65%: Configuration and Interleaving Visualizer */}
            <div className="stack" style={{ gap: "16px" }}>
              {/* Presets and Scenario Bar */}
              <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                  <div className="eyebrow">SYNCHRONIZATION SCENARIO & BENCHMARKS</div>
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
                        onClick={() => applyPreset(key as keyof typeof PRESETS)}
                      >
                        {val.label.split(" (")[0]}
                      </button>
                    ))}
                  </div>
                </div>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
                    gap: "12px",
                  }}
                >
                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      CONCURRENCY SCENARIO
                    </span>
                    <select
                      value={scenario}
                      onChange={(e) => setScenario(e.target.value as SyncScenario)}
                      style={{
                        padding: "8px 10px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        background: "var(--bg)",
                        fontWeight: 600,
                        fontSize: "13px",
                      }}
                    >
                      <option value="race_condition">Unsynchronized Shared Counter (Race Condition)</option>
                      <option value="mutex_counter">Mutex Protected Counter (Mutual Exclusion)</option>
                      <option value="bounded_buffer">Producer-Consumer Bounded Buffer (Semaphores)</option>
                    </select>
                  </label>

                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      SCHEDULE INTERLEAVING
                    </span>
                    <select
                      value={scheduleMode}
                      onChange={(e) => setScheduleMode(e.target.value as SyncScheduleMode)}
                      style={{
                        padding: "8px 10px",
                        borderRadius: "6px",
                        border: "1px solid var(--border)",
                        background: "var(--bg)",
                        fontWeight: 600,
                        fontSize: "13px",
                      }}
                    >
                      <option value="preemptive">Preemptive Interleaved (Triggers Races)</option>
                      <option value="cooperative">Cooperative Sequential (No Context Preemption)</option>
                    </select>
                  </label>

                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      THREAD COUNT
                    </span>
                    <input
                      type="number"
                      min={1}
                      max={8}
                      value={threads}
                      onChange={(e) => setThreads(Math.max(1, parseInt(e.target.value, 10) || 1))}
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

                  <label className="stack" style={{ gap: "4px" }}>
                    <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                      ITERATIONS PER THREAD
                    </span>
                    <input
                      type="number"
                      min={1}
                      max={10}
                      value={iterations}
                      onChange={(e) => setIterations(Math.max(1, parseInt(e.target.value, 10) || 1))}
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

                {scenario === "bounded_buffer" && (
                  <div
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: "20px",
                      padding: "10px 14px",
                      background: "var(--bg)",
                      borderRadius: "6px",
                      border: "1px solid var(--border)",
                    }}
                  >
                    <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "13px" }}>
                      <span className="small muted" style={{ fontWeight: 700 }}>Buffer Capacity (Slots):</span>
                      <input
                        type="number"
                        min={1}
                        max={8}
                        value={bufferSize}
                        onChange={(e) => setBufferSize(Math.max(1, parseInt(e.target.value, 10) || 1))}
                        style={{ width: "60px", padding: "4px 8px", fontSize: "12px", fontFamily: "var(--font-mono, monospace)" }}
                      />
                    </label>

                    <label style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "13px", cursor: "pointer" }}>
                      <input
                        type="checkbox"
                        checked={invertLocks}
                        onChange={(e) => setInvertLocks(e.target.checked)}
                      />
                      <span style={{ fontWeight: 600, color: invertLocks ? "#DC2626" : "var(--ink)" }}>
                        Invert Semaphore & Mutex acquisition order (Deadlock Trap!)
                      </span>
                    </label>
                  </div>
                )}

                <div className="row" style={{ justifyContent: "flex-end" }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    disabled={running}
                    onClick={runSimulation}
                    style={{ padding: "8px 18px", fontWeight: 700 }}
                  >
                    {running ? "Simulating..." : "Simulate Concurrency ⚡"}
                  </button>
                </div>
              </div>

              {/* Visual Thread & Buffer State Card */}
              {result && (
                <div className="card stack" style={{ gap: "14px", padding: "18px" }}>
                  <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <div className="eyebrow">CONCURRENT EXECUTION STATE</div>
                      <div className="small muted">
                        Visualizing thread synchronization status and shared memory state.
                      </div>
                    </div>
                  </div>

                  {/* Shared Counter Comparison Banner */}
                  {scenario !== "bounded_buffer" && (
                    <div
                      style={{
                        padding: "16px 20px",
                        borderRadius: "8px",
                        border: result.metrics.race_condition_occurred ? "2px solid #FCA5A5" : "2px solid #86EFAC",
                        background: result.metrics.race_condition_occurred ? "#FEF2F2" : "#F0FDF4",
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                      }}
                    >
                      <div>
                        <div className="small muted" style={{ fontWeight: 700 }}>
                          SHARED COUNTER VERIFICATION:
                        </div>
                        <div style={{ fontSize: "18px", fontWeight: 800, marginTop: "2px" }}>
                          Expected: {result.metrics.expected_value} &nbsp;|&nbsp; Actual Final Value:{" "}
                          <strong style={{ color: result.metrics.race_condition_occurred ? "#DC2626" : "#166534" }}>
                            {result.metrics.actual_value}
                          </strong>
                        </div>
                        <div className="small" style={{ marginTop: "4px" }}>
                          {result.metrics.race_condition_occurred
                            ? `⚠️ Race Condition! Lost ${result.metrics.lost_updates} update(s) due to preemptive interleavings.`
                            : "✓ Mutual exclusion maintained. Zero lost updates."}
                        </div>
                      </div>
                      <span
                        className="badge"
                        style={{
                          background: result.metrics.race_condition_occurred ? "#EF4444" : "#10B981",
                          color: "#FFF",
                          fontWeight: 800,
                          padding: "6px 12px",
                        }}
                      >
                        {result.metrics.race_condition_occurred ? "RACE CONDITION" : "MUTUAL EXCLUSION ✓"}
                      </span>
                    </div>
                  )}

                  {/* Bounded Buffer Visual Slots */}
                  {scenario === "bounded_buffer" && (
                    <div className="stack" style={{ gap: "10px" }}>
                      <div className="small muted" style={{ fontWeight: 700 }}>
                        BOUNDED BUFFER CAPACITY SLOTS ({bufferSize} SLOTS):
                      </div>
                      <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                        {Array.from({ length: bufferSize }).map((_, slotIdx) => {
                          const isOccupied = slotIdx < (result.final_state.buffer?.length ?? 0);
                          const item = result.final_state.buffer?.[slotIdx];

                          return (
                            <div
                              key={slotIdx}
                              style={{
                                width: "90px",
                                height: "70px",
                                borderRadius: "6px",
                                border: isOccupied ? "2px solid #3B82F6" : "2px dashed var(--border)",
                                background: isOccupied ? "#EFF6FF" : "var(--bg)",
                                display: "flex",
                                flexDirection: "column",
                                alignItems: "center",
                                justifyContent: "center",
                                gap: "2px",
                              }}
                            >
                              <span style={{ fontSize: "11px", fontWeight: 700, color: "var(--muted)" }}>
                                Slot {slotIdx}
                              </span>
                              <span style={{ fontSize: "13px", fontWeight: 800, color: isOccupied ? "#1D4ED8" : "var(--muted)" }}>
                                {isOccupied ? `Item: ${item}` : "EMPTY"}
                              </span>
                            </div>
                          );
                        })}
                      </div>

                      {result.metrics.deadlock_detected && (
                        <div
                          style={{
                            padding: "12px 16px",
                            borderRadius: "6px",
                            background: "#FEF2F2",
                            border: "1px solid #FCA5A5",
                            color: "#991B1B",
                            fontSize: "13px",
                            fontWeight: 600,
                          }}
                        >
                          ⚠️ FATAL DEADLOCK DETECTED! Both Producer and Consumer blocked due to inverted lock acquisition order (wait(mutex) before wait(empty/full)).
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Right 35%: Performance Metrics & Theoretical Profile */}
            <div className="stack" style={{ gap: "16px" }}>
              {result && (
                <MetricsGrid
                  title="Concurrency Metrics"
                  columns="1fr 1fr"
                  metrics={[
                    {
                      label: "Race Detected",
                      value: result.metrics.race_condition_occurred ? "YES" : "NO",
                      trend: result.metrics.race_condition_occurred ? "bad" : "good",
                      highlight: true,
                    },
                    {
                      label: "Deadlock Status",
                      value: result.metrics.deadlock_detected ? "DEADLOCKED" : "NO DEADLOCK",
                      trend: result.metrics.deadlock_detected ? "bad" : "good",
                    },
                    {
                      label: "Context Switches",
                      value: result.metrics.context_switches,
                      unit: "switches",
                    },
                    {
                      label: "Total Events",
                      value: result.events.length,
                      unit: "operations",
                    },
                  ]}
                />
              )}

              {/* Critical Section Invariants Card */}
              <div className="card stack" style={{ gap: "10px", padding: "16px" }}>
                <div className="eyebrow">CRITICAL SECTION REQUIREMENTS</div>
                <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "12px", lineHeight: "1.6", color: "var(--muted)" }}>
                  <li style={{ marginBottom: "6px" }}>
                    <strong>1. Mutual Exclusion:</strong> Only one thread can be in critical section at any given instant.
                  </li>
                  <li style={{ marginBottom: "6px" }}>
                    <strong>2. Progress:</strong> When no thread is in CS, threads requesting entry participate in immediate selection without indefinite postponement.
                  </li>
                  <li>
                    <strong>3. Bounded Waiting:</strong> Guaranteed limit on turns other threads can enter before a waiting thread enters (no starvation).
                  </li>
                </ul>
                <div style={{ marginTop: "6px" }}>
                  <Link
                    to="/syllabus/semaphores"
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
          aim="To study process synchronization, reproduce race conditions through non-atomic machine interleavings, and implement mutual exclusion using Mutexes and Counting Semaphores."
          prerequisites={[
            "Process address space sharing and threading",
            "Hardware atomicity and test-and-set instructions",
            "Classical synchronization problems (Producer-Consumer, Reader-Writer, Dining Philosophers)",
          ]}
          algorithmDescription="A race condition occurs when concurrent threads manipulate shared state without synchronization. Semaphores solve this by providing two atomic operations: wait() (P) decrements and blocks if zero; signal() (V) increments and unblocks waiting threads."
          pseudocode={`// Producer-Consumer with Semaphores
Semaphore mutex = 1;
Semaphore empty = N; // buffer capacity
Semaphore full = 0;

// Producer
produce_item();
wait(empty);
wait(mutex);
insert_into_buffer();
signal(mutex);
signal(full);

// Consumer
wait(full);
wait(mutex);
remove_from_buffer();
signal(mutex);
signal(empty);
consume_item();`}
          flowchartMermaid={SYNC_FLOWCHART}
          formulas={[
            {
              name: "Machine Instruction Expansion of Counter++",
              formula: "1. reg = counter; 2. reg = reg + 1; 3. counter = reg",
              note: "Preemption between steps 1 and 3 loses updates.",
            },
            {
              name: "Semaphore Invariant",
              formula: "Value(S) = Initial_Value + Signals(S) − Waits(S)",
              note: "If S < 0, |S| indicates exact count of blocked threads in queue.",
            },
          ]}
          pitfalls={[
            "NEVER invert wait(empty) and wait(mutex): calling wait(mutex) first causes deadlock when the buffer is full.",
            "Do not omit signal() in exception handlers or early return paths (causes permanent resource leak).",
            "Spinlocks (busy-waiting semaphores) waste CPU cycles on uniprocessors; sleep-based semaphores must be used.",
          ]}
          complexity={{
            time: "O(threads × iterations)",
            space: "O(buffer_size)",
            preemptive: scheduleMode === "preemptive",
          }}
        />
      )}

      {/* TAB 3: STEP-BY-STEP EXECUTION TRACE */}
      {activeTab === "steptrace" && result && (
        <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
          <div className="eyebrow">CONCURRENT THREAD INTERLEAVING LOG ({result.events.length} Events)</div>
          <div style={{ border: "1px solid var(--border)", borderRadius: "6px", overflow: "hidden" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
              <thead>
                <tr style={{ background: "var(--bg)", textAlign: "left", borderBottom: "1px solid var(--border)" }}>
                  <th style={{ padding: "8px 12px" }}>Seq #</th>
                  <th style={{ padding: "8px 12px" }}>Thread</th>
                  <th style={{ padding: "8px 12px" }}>Action</th>
                  <th style={{ padding: "8px 12px" }}>Message</th>
                </tr>
              </thead>
              <tbody>
                {result.events.map((ev, idx) => (
                  <tr key={idx} style={{ borderBottom: "1px solid var(--border)" }}>
                    <td style={{ padding: "8px 12px", fontFamily: "var(--font-mono, monospace)" }}>
                      #{ev.seq}
                    </td>
                    <td style={{ padding: "8px 12px", fontWeight: 700 }}>
                      {ev.entity_id ?? "SYSTEM"}
                    </td>
                    <td style={{ padding: "8px 12px" }}>
                      <span className="badge small" style={{ textTransform: "uppercase" }}>
                        {ev.type}
                      </span>
                    </td>
                    <td style={{ padding: "8px 12px" }}>
                      {ev.message}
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
          title="SYNCHRONIZATION & CONCURRENCY VIVA QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
