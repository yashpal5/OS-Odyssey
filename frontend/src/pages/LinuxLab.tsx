import React, { useEffect, useRef, useState } from "react";
import {
  LabHeader,
  LabTabs,
  ReviewQuestionsCard,
} from "../components/lab";
import { api, ApiError } from "../lib/api";
import type { LinuxExperimentDescriptor, LinuxRunResult } from "../lib/types";

interface TerminalLine {
  id: string;
  type: "command" | "stdout" | "stderr" | "system";
  text: string;
  cwd?: string;
}

const REVIEW_QUESTIONS = [
  {
    id: "q1",
    question: "What is the /proc virtual filesystem in Linux, and does it occupy space on disk?",
    type: "conceptual" as const,
    modelAnswer:
      "/proc is a pseudo-filesystem (procfs) dynamically generated in memory by the Linux kernel. It acts as an interface to internal kernel data structures and process tables. It occupies 0 bytes on the physical hard drive, existing exclusively in RAM while the kernel is running.",
    keyTalkingPoints: [
      "/proc/meminfo contains real-time RAM allocation and buffer cache stats.",
      "/proc/cpuinfo exposes processor model, cores, and cache hierarchy.",
      "/proc/[PID]/ maps to an individual process's memory maps, file descriptors, and status.",
    ],
  },
  {
    id: "q2",
    question: "How do fork() and exec() collaborate to create and run a new program in UNIX/Linux?",
    type: "viva" as const,
    modelAnswer:
      "fork() clones the calling process, duplicating its address space, file descriptor table, and registers with a new PID (returns 0 to the child and child's PID to parent). exec() (e.g. execve) then replaces the child's address space and program code with the new executable binary, starting execution at main().",
    keyTalkingPoints: [
      "fork() creates an exact duplicate via Copy-on-Write (CoW).",
      "exec() does not create a new process; it overwrites the existing child process image.",
      "The parent calls wait() to reap child exit status and prevent zombie states.",
    ],
  },
  {
    id: "q3",
    question: "What does the UNIX file permission octal mask 'chmod 754' mean?",
    type: "numerical" as const,
    modelAnswer:
      "In UNIX octal notation: Read (r)=4, Write (w)=2, Execute (x)=1.\n- 7 (Owner): 4+2+1 = rwx (read, write, execute)\n- 5 (Group): 4+0+1 = r-x (read, execute)\n- 4 (Others): 4+0+0 = r-- (read only)",
    keyTalkingPoints: [
      "User/Owner (U), Group (G), Others (O).",
      "Special bits: SetUID (4000), SetGID (2000), Sticky bit (1000).",
    ],
  },
  {
    id: "q4",
    question: "What happens when a process sends SIGKILL (signal 9) vs SIGTERM (signal 15) to another process?",
    type: "viva" as const,
    modelAnswer:
      "SIGTERM (15) is a polite termination request that can be caught, handled, or ignored by the target process, allowing it to save state, close files, and perform cleanup. SIGKILL (9) is handled directly by the kernel and CANNOT be caught, blocked, or ignored, immediately destroying the target process.",
    keyTalkingPoints: [
      "SIGTERM allows graceful shutdown.",
      "SIGKILL immediately revokes process scheduling and frees memory.",
    ],
  },
];

const GUIDED_EXPERIMENTS = [
  {
    category: "1. Process Management",
    title: "Process Tree & States",
    cmd: "ps aux",
    desc: "Inspect PID/PPID hierarchy, CPU% and MEM% utilization, and process states (R=Running, S=Sleeping).",
  },
  {
    category: "2. Memory Exploration",
    title: "Virtual Memory & Proc Meminfo",
    cmd: "cat /proc/meminfo | grep -E 'MemTotal|MemFree|Cached|Swap'",
    desc: "Analyze RAM capacity, active vs cached memory buffers, and virtual swap space allocation.",
  },
  {
    category: "3. CPU & Architecture",
    title: "CPU Topology & Features",
    cmd: "lscpu",
    desc: "Examine multicore topology, hyperthreading, L1/L2/L3 hardware cache sizes, and ISA flags.",
  },
  {
    category: "4. Storage & Filesystem",
    title: "Disk Space & Inode Hierarchy",
    cmd: "df -h && ls -lai /home/student",
    desc: "Inspect mount points, available blocks, and examine file Inode numbers and link counts.",
  },
  {
    category: "5. Process Creation & Compilation",
    title: "Compile C Program with GCC",
    cmd: "gcc -o hello hello.c && ./hello",
    desc: "Compile and execute a C program demonstrating standard system calls.",
  },
  {
    category: "6. Text Processing Pipelines",
    title: "UNIX Piping & Redirection",
    cmd: "cat grades.csv | grep 'A' | wc -l",
    desc: "Combine stdout and stdin with the pipe operator (|) to filter records and count matches.",
  },
  {
    category: "7. System Calls",
    title: "System Call Tracing (strace)",
    cmd: "strace -c ls",
    desc: "Count and profile every kernel system call invoked during an execution.",
  },
];

export const LinuxLab: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>("terminal");
  const [sessionId] = useState<string>(() => "session-" + Math.random().toString(36).substring(2, 9));
  const [cwd, setCwd] = useState<string>("/home/student");
  const [inputCmd, setInputCmd] = useState<string>("");
  const [terminalLines, setTerminalLines] = useState<TerminalLine[]>([
    {
      id: "init-1",
      type: "system",
      text: "OS Odyssey Virtual Linux Environment v2.0 (Ubuntu-compatible x86_64)",
    },
    {
      id: "init-2",
      type: "system",
      text: "Type 'help' for available commands, or select a guided experiment from the panel on the right.",
    },
  ]);
  const [history, setHistory] = useState<string[]>([]);
  const [historyIndex, setHistoryIndex] = useState<number>(-1);
  const [isExecuting, setIsExecuting] = useState<boolean>(false);

  // Inspector mode state
  const [experiments, setExperiments] = useState<LinuxExperimentDescriptor[]>([]);
  const [selectedId, setSelectedId] = useState<string>("process_tree");
  const [processLimit, setProcessLimit] = useState<number>(10);
  const [memUnit, setMemUnit] = useState<string>("MB");
  const [inspectorLoading, setInspectorLoading] = useState(false);
  const [inspectorResult, setInspectorResult] = useState<LinuxRunResult | null>(null);
  const [inspectorError, setInspectorError] = useState<ApiError | null>(null);

  const terminalEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    api
      .getLinuxExperiments()
      .then((data) => {
        setExperiments(data);
        if (data.length > 0) setSelectedId(data[0].id);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    terminalEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [terminalLines]);

  const handleCommandSubmit = async (e?: React.FormEvent, overrideCmd?: string) => {
    if (e) e.preventDefault();
    const cmdToRun = (overrideCmd !== undefined ? overrideCmd : inputCmd).trim();
    if (!cmdToRun) return;

    if (overrideCmd === undefined) {
      setInputCmd("");
      setHistory((prev) => [...prev, cmdToRun]);
      setHistoryIndex(-1);
    }

    if (cmdToRun === "clear") {
      setTerminalLines([]);
      return;
    }

    const commandEntry: TerminalLine = {
      id: "cmd-" + Date.now(),
      type: "command",
      text: cmdToRun,
      cwd: cwd,
    };
    setTerminalLines((prev) => [...prev, commandEntry]);
    setIsExecuting(true);

    try {
      const res = await api.execTerminalCommand(sessionId, cmdToRun);
      setCwd(res.cwd);

      const newLines: TerminalLine[] = [];
      if (res.stdout) {
        newLines.push({
          id: "out-" + Date.now(),
          type: "stdout",
          text: res.stdout,
        });
      }
      if (res.stderr) {
        newLines.push({
          id: "err-" + Date.now(),
          type: "stderr",
          text: res.stderr,
        });
      }
      setTerminalLines((prev) => [...prev, ...newLines]);
    } catch (err) {
      setTerminalLines((prev) => [
        ...prev,
        {
          id: "err-" + Date.now(),
          type: "stderr",
          text: `Error connecting to virtual Linux sandbox: ${err}\n`,
        },
      ]);
    } finally {
      setIsExecuting(false);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "ArrowUp") {
      e.preventDefault();
      if (history.length === 0) return;
      const nextIdx = historyIndex === -1 ? history.length - 1 : Math.max(0, historyIndex - 1);
      setHistoryIndex(nextIdx);
      setInputCmd(history[nextIdx]);
    } else if (e.key === "ArrowDown") {
      e.preventDefault();
      if (historyIndex === -1) return;
      const nextIdx = historyIndex + 1;
      if (nextIdx >= history.length) {
        setHistoryIndex(-1);
        setInputCmd("");
      } else {
        setHistoryIndex(nextIdx);
        setInputCmd(history[nextIdx]);
      }
    } else if (e.key === "Tab") {
      e.preventDefault();
      const common = [
        "ls",
        "cd",
        "cat",
        "pwd",
        "mkdir",
        "touch",
        "grep",
        "notes.txt",
        "hello.c",
        "grades.csv",
        "projects",
        "/proc/meminfo",
        "/proc/cpuinfo",
      ];
      const match = common.find((item) => item.startsWith(inputCmd));
      if (match) setInputCmd(match);
    }
  };

  const handleReset = async () => {
    if (!window.confirm("Reset the virtual Linux sandbox to its initial clean state?")) return;
    try {
      const res = await api.resetTerminalSession(sessionId);
      setCwd(res.cwd);
      setTerminalLines([
        {
          id: "reset-" + Date.now(),
          type: "system",
          text: "=== Virtual Linux filesystem and environment reset to initial state ===",
        },
      ]);
    } catch (err) {
      alert("Failed to reset session: " + err);
    }
  };

  const runInspectorExperiment = async () => {
    setInspectorLoading(true);
    setInspectorError(null);
    try {
      const params: Record<string, unknown> = {};
      if (selectedId === "process_tree") params.limit = processLimit;
      if (selectedId === "memory_stats") params.unit = memUnit;

      const res = await api.runLinuxExperiment(selectedId, params);
      setInspectorResult(res);
    } catch (e) {
      if (e instanceof ApiError) setInspectorError(e);
      else setInspectorError(new ApiError(0, "RUN_ERROR", String(e)));
    } finally {
      setInspectorLoading(false);
    }
  };

  const insertAndRunCommand = (cmd: string) => {
    setActiveTab("terminal");
    handleCommandSubmit(undefined, cmd);
  };

  return (
    <div className="stack" style={{ gap: "20px" }}>
      {/* Redesigned Lab Header */}
      <LabHeader
        labNumber="LAB 07"
        category="LINUX SYSTEM PROGRAMMING"
        title="Virtual Linux System & Shell Workbench"
        description="Safe, persistent in-browser Linux experimentation environment. Execute shell pipelines, explore the /proc virtual filesystem, compile C system calls, inspect process trees, and analyze permissions."
        theoryLessonId="linux-kernel-architecture"
        theoryLessonTitle="Linux Kernel Architecture"
        statusBadge="x86_64 Sandbox"
        learningObjectives={[
          "Interactive Bash Shell & Standard I/O Redirection",
          "/proc Virtual Filesystem Inspection (meminfo, cpuinfo)",
          "UNIX File Permissions & Inode Hierarchies",
          "fork(), exec(), and Process Lifecycle Tracing",
        ]}
      />

      {/* Segmented Lab Navigation Tabs */}
      <LabTabs
        tabs={[
          { id: "terminal", label: "Interactive Linux Terminal", icon: "💻" },
          { id: "guided", label: "7 Guided Experiments", icon: "🚀", badge: GUIDED_EXPERIMENTS.length },
          { id: "inspector", label: "Structured System Inspector", icon: "🔬" },
          { id: "review", label: "Linux Viva & Review Questions", icon: "📝", badge: REVIEW_QUESTIONS.length },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {/* TAB 1: TERMINAL & QUICK EXPERIMENTS */}
      {activeTab === "terminal" && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "minmax(0, 2fr) minmax(320px, 1fr)",
            gap: "20px",
            alignItems: "start",
          }}
        >
          {/* Left Column: Interactive Dark Terminal Window */}
          <div className="stack" style={{ gap: "10px" }}>
            <div
              style={{
                background: "#0D1117",
                borderRadius: "8px",
                border: "1px solid #30363D",
                boxShadow: "0 4px 14px rgba(0,0,0,0.25)",
                display: "flex",
                flexDirection: "column",
                overflow: "hidden",
                minHeight: "480px",
              }}
            >
              {/* Terminal Title Bar with Traffic Lights */}
              <div
                style={{
                  background: "#161B22",
                  borderBottom: "1px solid #30363D",
                  padding: "10px 16px",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <span style={{ width: "12px", height: "12px", borderRadius: "50%", background: "#FF5F56", display: "inline-block" }} />
                  <span style={{ width: "12px", height: "12px", borderRadius: "50%", background: "#FFBD2E", display: "inline-block" }} />
                  <span style={{ width: "12px", height: "12px", borderRadius: "50%", background: "#27C93F", display: "inline-block" }} />
                  <span
                    style={{
                      fontFamily: "var(--font-mono, monospace)",
                      fontSize: "12px",
                      color: "#8B949E",
                      marginLeft: "12px",
                      fontWeight: 600,
                    }}
                  >
                    student@os-odyssey:{cwd}
                  </span>
                </div>

                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <button
                    type="button"
                    onClick={() => setTerminalLines([])}
                    style={{
                      border: "none",
                      background: "transparent",
                      color: "#8B949E",
                      fontSize: "11px",
                      cursor: "pointer",
                      padding: "2px 6px",
                    }}
                    title="Clear screen (Ctrl+L)"
                  >
                    Clear
                  </button>
                  <button
                    type="button"
                    onClick={handleReset}
                    style={{
                      border: "1px solid #30363D",
                      background: "#21262D",
                      color: "#C9D1D9",
                      fontSize: "11px",
                      borderRadius: "4px",
                      cursor: "pointer",
                      padding: "3px 8px",
                      fontWeight: 600,
                    }}
                    title="Reset filesystem"
                  >
                    ↺ Reset Sandbox
                  </button>
                </div>
              </div>

              {/* Terminal Output Log Area */}
              <div
                style={{
                  flex: 1,
                  padding: "16px",
                  fontFamily: "var(--font-mono, monospace)",
                  fontSize: "13px",
                  lineHeight: "1.5",
                  color: "#E6EDF3",
                  overflowY: "auto",
                  maxHeight: "440px",
                  display: "flex",
                  flexDirection: "column",
                  gap: "6px",
                }}
                onClick={() => inputRef.current?.focus()}
              >
                {terminalLines.map((line) => {
                  if (line.type === "system") {
                    return (
                      <div key={line.id} style={{ color: "#8B949E", fontStyle: "italic" }}>
                        {line.text}
                      </div>
                    );
                  }
                  if (line.type === "command") {
                    return (
                      <div key={line.id} style={{ color: "#58A6FF", display: "flex", gap: "6px" }}>
                        <span style={{ color: "#7EE787", fontWeight: 700 }}>student@os-odyssey:</span>
                        <span style={{ color: "#79C0FF" }}>{line.cwd ?? "~"}$</span>
                        <span style={{ color: "#F0F6FC", fontWeight: 600 }}>{line.text}</span>
                      </div>
                    );
                  }
                  if (line.type === "stderr") {
                    return (
                      <div key={line.id} style={{ color: "#FF7B72", whiteSpace: "pre-wrap" }}>
                        {line.text}
                      </div>
                    );
                  }
                  return (
                    <div key={line.id} style={{ color: "#C9D1D9", whiteSpace: "pre-wrap" }}>
                      {line.text}
                    </div>
                  );
                })}
                <div ref={terminalEndRef} />
              </div>

              {/* Terminal Input Line */}
              <form
                onSubmit={handleCommandSubmit}
                style={{
                  background: "#161B22",
                  borderTop: "1px solid #30363D",
                  padding: "10px 16px",
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                }}
              >
                <span style={{ color: "#7EE787", fontFamily: "var(--font-mono, monospace)", fontWeight: 700, fontSize: "13px" }}>
                  student@os-odyssey:
                </span>
                <span style={{ color: "#79C0FF", fontFamily: "var(--font-mono, monospace)", fontSize: "13px" }}>
                  {cwd}$
                </span>
                <input
                  ref={inputRef}
                  type="text"
                  value={inputCmd}
                  disabled={isExecuting}
                  onChange={(e) => setInputCmd(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder={isExecuting ? "Executing command..." : "Type command here (e.g. ls, ps aux, cat /proc/meminfo)..."}
                  style={{
                    flex: 1,
                    background: "transparent",
                    border: "none",
                    outline: "none",
                    color: "#F0F6FC",
                    fontFamily: "var(--font-mono, monospace)",
                    fontSize: "13px",
                  }}
                />
              </form>
            </div>
          </div>

          {/* Right Column: Guided Experiment Quick Launchers */}
          <div className="stack" style={{ gap: "14px" }}>
            <div className="card stack" style={{ gap: "10px", padding: "16px" }}>
              <div className="eyebrow" style={{ color: "var(--accent)" }}>
                QUICK EXPERIMENT INSERTION
              </div>
              <p className="small muted" style={{ margin: 0 }}>
                Click any experiment command to dispatch it directly into the terminal sandbox.
              </p>

              <div style={{ display: "flex", flexDirection: "column", gap: "8px", marginTop: "4px" }}>
                {GUIDED_EXPERIMENTS.map((exp, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => insertAndRunCommand(exp.cmd)}
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "flex-start",
                      textAlign: "left",
                      gap: "4px",
                      padding: "10px 12px",
                      borderRadius: "6px",
                      border: "1px solid var(--border)",
                      background: "var(--card)",
                      cursor: "pointer",
                      transition: "all 0.15s ease",
                    }}
                  >
                    <div className="row" style={{ justifyContent: "space-between", width: "100%" }}>
                      <span style={{ fontSize: "12px", fontWeight: 700, color: "var(--ink)" }}>
                        {exp.title}
                      </span>
                      <span className="small" style={{ color: "var(--accent)", fontWeight: 700 }}>
                        Run ⚡
                      </span>
                    </div>
                    <code
                      style={{
                        fontSize: "11px",
                        background: "var(--bg)",
                        padding: "2px 6px",
                        borderRadius: "3px",
                        color: "var(--accent)",
                      }}
                    >
                      {exp.cmd}
                    </code>
                  </button>
                ))}
              </div>
            </div>

            <div className="card stack" style={{ gap: "8px", padding: "16px" }}>
              <div className="eyebrow">COMMON SHORTCUTS</div>
              <div style={{ fontSize: "12px", lineHeight: "1.6", color: "var(--muted)" }}>
                <div>• <strong>Tab</strong>: Autocomplete file & command paths</div>
                <div>• <strong>Up/Down Arrows</strong>: Command history navigation</div>
                <div>• <strong>clear</strong>: Clear terminal scrollback</div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: GUIDED EXPERIMENTS */}
      {activeTab === "guided" && (
        <div className="stack" style={{ gap: "16px" }}>
          <div className="eyebrow">7 CURRICULUM GUIDED LINUX EXPERIMENTS</div>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
              gap: "16px",
            }}
          >
            {GUIDED_EXPERIMENTS.map((exp, idx) => (
              <div
                key={idx}
                className="card stack"
                style={{
                  gap: "10px",
                  padding: "18px",
                  justifyContent: "space-between",
                }}
              >
                <div>
                  <span className="badge small" style={{ marginBottom: "6px" }}>
                    {exp.category}
                  </span>
                  <h3 style={{ margin: "2px 0 6px 0", fontSize: "16px" }}>{exp.title}</h3>
                  <p className="small muted" style={{ margin: "0 0 10px 0", lineHeight: "1.5" }}>
                    {exp.desc}
                  </p>
                  <pre
                    style={{
                      background: "var(--bg)",
                      border: "1px solid var(--border)",
                      padding: "8px 10px",
                      borderRadius: "4px",
                      fontSize: "12px",
                      fontFamily: "var(--font-mono, monospace)",
                      color: "var(--accent)",
                      margin: 0,
                      overflowX: "auto",
                    }}
                  >
                    {exp.cmd}
                  </pre>
                </div>
                <button
                  type="button"
                  className="btn btn-primary small"
                  style={{ alignSelf: "flex-start", marginTop: "10px" }}
                  onClick={() => insertAndRunCommand(exp.cmd)}
                >
                  Run in Sandbox Terminal ⚡
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 3: STRUCTURED INSPECTOR */}
      {activeTab === "inspector" && (
        <div className="stack" style={{ gap: "20px" }}>
          <div className="card stack" style={{ gap: "16px", padding: "20px" }}>
            <div className="eyebrow">STRUCTURED LINUX METRIC INSPECTOR</div>
            <p className="small muted" style={{ margin: 0 }}>
              Queries kernel structures directly via backend adapter APIs and outputs typed JSON payloads.
            </p>

            <div className="row" style={{ gap: "12px", alignItems: "center", flexWrap: "wrap" }}>
              <label className="stack" style={{ gap: "4px" }}>
                <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                  KERNEL EXPERIMENT
                </span>
                <select
                  value={selectedId}
                  onChange={(e) => setSelectedId(e.target.value)}
                  style={{
                    padding: "8px 12px",
                    borderRadius: "6px",
                    border: "1px solid var(--border)",
                    background: "var(--bg)",
                    fontWeight: 600,
                  }}
                >
                  {experiments.map((exp) => (
                    <option key={exp.id} value={exp.id}>
                      {exp.name} ({exp.category})
                    </option>
                  ))}
                </select>
              </label>

              {selectedId === "process_tree" && (
                <label className="stack" style={{ gap: "4px" }}>
                  <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                    PROCESS LIMIT
                  </span>
                  <input
                    type="number"
                    min={1}
                    max={50}
                    value={processLimit}
                    onChange={(e) => setProcessLimit(parseInt(e.target.value, 10) || 10)}
                    style={{ padding: "8px", width: "80px", borderRadius: "6px", border: "1px solid var(--border)" }}
                  />
                </label>
              )}

              {selectedId === "memory_stats" && (
                <label className="stack" style={{ gap: "4px" }}>
                  <span className="small muted" style={{ fontWeight: 700, fontSize: "11px" }}>
                    UNIT
                  </span>
                  <select
                    value={memUnit}
                    onChange={(e) => setMemUnit(e.target.value)}
                    style={{ padding: "8px", borderRadius: "6px", border: "1px solid var(--border)" }}
                  >
                    <option value="KB">Kilobytes (KB)</option>
                    <option value="MB">Megabytes (MB)</option>
                    <option value="GB">Gigabytes (GB)</option>
                  </select>
                </label>
              )}

              <button
                type="button"
                className="btn btn-primary"
                disabled={inspectorLoading}
                onClick={runInspectorExperiment}
                style={{ alignSelf: "flex-end", padding: "8px 18px", fontWeight: 700 }}
              >
                {inspectorLoading ? "Querying..." : "Execute Query ⚡"}
              </button>
            </div>

            {inspectorError && (
              <div className="card" style={{ background: "#FEF2F2", borderColor: "#FCA5A5", color: "#991B1B" }}>
                <strong>Inspector Error [{inspectorError.code}]:</strong> {inspectorError.message}
              </div>
            )}

            {inspectorResult && (
              <div className="stack" style={{ gap: "10px", marginTop: "12px" }}>
                <div className="eyebrow">STRUCTURED INSPECTOR OUTPUT</div>
                <pre
                  style={{
                    background: "var(--bg)",
                    border: "1px solid var(--border)",
                    borderRadius: "6px",
                    padding: "16px",
                    fontFamily: "var(--font-mono, monospace)",
                    fontSize: "12px",
                    lineHeight: "1.5",
                    maxHeight: "360px",
                    overflowY: "auto",
                  }}
                >
                  {JSON.stringify(inspectorResult.parsed_data || inspectorResult.stdout, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 4: REVIEW QUESTIONS */}
      {activeTab === "review" && (
        <ReviewQuestionsCard
          title="LINUX & SYSTEM CALLS VIVA & UNIVERSITY EXAM REVIEW QUESTIONS"
          questions={REVIEW_QUESTIONS}
        />
      )}
    </div>
  );
};
