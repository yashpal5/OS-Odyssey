# OS Odyssey — Rehearsed Demonstration Script (Acceptance Evaluation)

This script provides an exact, step-by-step walkthrough for evaluators, instructors, and demonstration viva sessions. It directly aligns with **Document 07 (Testing & Acceptance Criteria) §7**.

---

## 1. Environment Verification & Health Check

### Web Interface
1. Navigate to `http://localhost:5173`.
2. Notice the navigation rail indicating engine connectivity: `v0.1.0 · Core Engines Active`.
3. Check the four stat summary cards:
   - **Total Topics**: 52 (100% syllabus representation)
   - **Core Deep Labs**: 6 active interactive simulation labs
   - **Guided Topics**: 46 structured conceptual lessons with interactive models
   - **Syllabus Units**: Units 1, 2, 3, 4 fully indexed

### CLI Interface
Run from terminal:
```bash
./scripts/os-odyssey health
# or on Windows:
.\scripts\os-odyssey.cmd health
```
**Expected Output**:
```
OS Odyssey 0.1.0 — engine OK
  cpu-scheduling       available
  memory-allocation    available
  deadlock             available
  synchronization      available
  page-replacement     available
  disk-scheduling      available
```

---

## 2. CPU Scheduling: Gantt Replay & Metric Derivation

1. Navigate to **CPU Lab** (`/labs/cpu-scheduling`).
2. Select algorithm: **Round Robin** with Time Quantum **$q = 2$**.
3. Load Preset: **Textbook Baseline**.
4. Click **Run Simulation**.
5. **Demonstrate Replay & Invariants**:
   - Inspect the interactive Gantt chart segments: Observe $P1$ executing for 2 time units, yielding to $P2$, and rotating back through the ready queue.
   - Trace Event Log: Show transition events (`PROCESS_DISPATCHED`, `QUANTUM_EXPIRED`, `PROCESS_COMPLETED`).
   - Metric Explanation: Point out average waiting time ($\bar{W}$) and turnaround time ($\bar{T}$), and explain how preemption affects turnaround variance.

---

## 3. Multi-Algorithm Benchmark Comparison

1. Navigate to **Compare** (`/compare`).
2. Select Module: **CPU Scheduling**.
3. Ensure algorithms selected: **FCFS**, **SJF**, **SRTF**, and **Round Robin**.
4. Click **Run Comparison**.
5. **Demonstrate Observations**:
   - Examine the comparative summary table:
     - Shortest Remaining Time First (SRTF) yields the lowest average waiting time.
     - First-Come, First-Served (FCFS) exhibits higher waiting time due to the convoy effect.
   - Point out the automatically generated **plain-language observations**:
     > *"SRTF gives the lowest avg waiting time; FCFS is weakest."*

---

## 4. Virtual Memory: Page Replacement & Fault Diagnostics

1. Navigate to **Paging Lab** (`/labs/page-replacement`).
2. Select algorithm: **FIFO**, Frame Count: **3**.
3. Load Preset: **Silberschatz Textbook (7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1)**.
4. Click **Run Simulation**.
5. **Demonstrate Trace**:
   - Inspect the frame allocation table: At step 4 (reference `2`), frame 0 holding `7` is evicted (page fault).
   - Switch algorithm to **LRU** or **Optimal** and re-run to demonstrate page fault reduction on the exact same reference sequence.

---

## 5. Deadlock Lab: Banker's Safety & Request Safety

1. Navigate to **Deadlock Lab** (`/labs/deadlock`).
2. Select sub-mode: **Banker's Safety Algorithm**.
3. Load Preset: **5 Processes, 3 Resource Types (Safe Baseline)**.
4. Click **Run Safety Analysis**.
5. **Demonstrate Invariant Trace**:
   - Review Need Matrix: $\text{Need} = \text{Max} - \text{Allocation}$.
   - Step through Work Vector updates: Process $P1$ executes ($\text{Need} \le \text{Work}$), releases allocation back into available pool.
   - Verify Safe Sequence: $P1 \rightarrow P3 \rightarrow P4 \rightarrow P0 \rightarrow P2$.
   - Switch to **Deadlock Detection** to demonstrate cycle isolation when resource allocation is unresolvable.

---

## 6. Storage & Rotary Seek: Disk Scheduling Lab

1. Navigate to **Disk Lab** (`/labs/disk`).
2. Select algorithm: **SSTF**, Initial Head: **53**, Queue: `98, 183, 37, 122, 14, 124, 65, 67`.
3. Click **Run Disk Simulation**.
4. **Demonstrate Trajectory Plot**:
   - Observe head seek path visiting $65 \rightarrow 67 \rightarrow 37 \rightarrow 14 \rightarrow 98 \rightarrow 122 \rightarrow 124 \rightarrow 183$.
   - Total head movement: **236 cylinders** (vs **640 cylinders** under FCFS).
   - Re-run with **SCAN** (direction up) to observe the elevator sweep reaching cylinder boundary 199 before reversing.

---

## 7. Concurrency & Synchronization: Controlled Interleavings

1. Navigate to **Sync Lab** (`/labs/synchronization`).
2. Select Scenario: **Race Condition (Lost Update)**, Schedule Mode: **Preemptive**.
3. Click **Simulate Interleavings**.
4. **Demonstrate Race Condition**:
   - Observe micro-steps: $T1$ reads counter $0$, preempts. $T2$ reads counter $0$, computes, writes $1$. $T1$ resumes with stale register value and writes $1$, causing a **Lost Update**.
   - Show status banner: *"RACE CONDITION OBSERVED! 1 lost update(s). Final counter: 2 (expected: 4)"*.
5. Switch to **Mutex Protected Counter** and re-simulate:
   - Prove mutual exclusion invariant: serialized lock acquisition guarantees final counter is exactly $4$ with zero lost updates.

---

## 8. Safe Linux Experimentation Laboratory

1. Navigate to **Linux Lab** (`/labs/linux`).
2. Select probe: **CPU Architecture & Core Topology** (`lscpu`).
3. Click **Execute**.
4. **Demonstrate Output**:
   - Inspect live system architecture, CPU core topology, and OS platform details.
   - Switch to **Process Hierarchy & States** (`ps -eo ...`) to view running processes, PIDs, and memory percentages.
   - Explain sandbox security: **Zero arbitrary shell evaluation**; all commands run through validated introspection adapters.

---

## 9. Comprehensive Syllabus & Exam Self-Assessment

1. Navigate to **Syllabus Explorer** (`/syllabus`).
2. Click on any topic (e.g., **CPU Scheduling Algorithms** or **Banker's Algorithm**).
3. **Demonstrate Lesson Content**:
   - Architectural fundamentals and Mermaid system flow diagrams.
   - Key exam pitfalls, university focus areas, and worked trade-offs.
   - One-click launch button to jump directly into the corresponding simulation lab.
4. Navigate to **Exam Practice** (`/practice`).
   - Select Unit 1 or Unit 3.
   - Answer an MCQ and enter a numerical value (e.g. Average Waiting Time calculation).
   - Click **Submit Answers for Server Grading**.
   - Review immediate percentage score, correct/incorrect badges, and full step-by-step mathematical explanations.

---

## 10. CLI Parity & Trace Verification

Run CLI comparison against API output:
```bash
# Terminal execution matches web engine exactly
./scripts/os-odyssey cpu-schedule --input data/sample-workloads/cpu-basic.json --json
```
- Compare metrics, event sequence, and Gantt timings: **identical values down to floating-point precision**.
- Run automated test suite:
```bash
cd backend
.venv\Scripts\python -m pytest tests -v
# 354 passed tests in ~3.2s
```
