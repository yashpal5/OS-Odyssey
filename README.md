# OS Odyssey — Interactive Operating Systems Learning & Experimentation Laboratory

> **Milestone 4 (M4) Submission Freeze**: React 19/TypeScript · Python/FastAPI · Bash/CMD CLI · 100% 4-Unit Syllabus Coverage · 354 Automated Tests

---

## 1. Overview

**OS Odyssey** is a hybrid, local-first learning laboratory for the standard undergraduate four-unit Operating Systems syllabus. Rather than relying on static diagrams or disconnected code snippets, OS Odyssey ties together:
1. **Interactive Simulation Laboratories**: Deterministic, replayable discrete-event engines:
   - **CPU Scheduling Lab**: FCFS, SJF, SRTF, Round Robin, Priority (Static & Preemptive) with Gantt charts.
   - **Memory Allocation Lab**: First-Fit, Best-Fit, Worst-Fit dynamic partition allocation with fragmentation metrics.
   - **Page Replacement Lab**: FIFO, LRU, and Optimal with frame-by-frame hit/fault traces and Bélády's anomaly tests.
   - **Deadlock Management Lab**: Banker's Safety Algorithm, Need Matrix derivation, and Cycle Detection.
   - **Disk Scheduling Lab**: FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK with rotary head seek-trace plots.
   - **Synchronization Lab**: Controlled discrete micro-step interleavings, race condition (lost update) demonstrations, mutex serialization, and semaphore bounded buffer coordination.
   - **Safe Linux Lab**: Bounded, allowlisted kernel introspection probes (`ps`, `meminfo`, `lscpu`, `fd`, `df`) without arbitrary shell execution risks.
2. **Comprehensive Syllabus Coverage**: All 52 syllabus topics across Units 1–4 indexed with learning objectives, key conceptual insights, architectural flow diagrams, and structured lesson materials.
3. **Multi-Algorithm Comparison Workbench**: Real-time evaluation of competing OS policies on identical deterministic workloads with calculated metrics (turnaround, waiting time, throughput, utilization, context switches, head movements, fault rates).
4. **Unified Dual Interface**: Web interface (React 19 + TypeScript + Vite) and Terminal interface (Bash, PowerShell, and Batch CLI) consuming the exact same underlying simulation core.
5. **Self-Assessment & Grading Engine**: Unit 1–4 question banks with MCQs and numerical calculations featuring server-side tolerant grading and step-by-step mathematical explanations.
6. **Reproducible Evidence**: Run activity logging, JSON/CSV data export, and test suite verification.

---

## 2. Architecture & Design Direction

- **Visual Tokens**: Warm beige canvas (`#F3F0E8`), rounded off-white panels (`#FBFAF6`), near-black editorial typography (`#111318`), vivid orange accent (`#EF6B3A`), and clear tabular presentation.
- **Backend**: FastAPI + Pydantic v2 + discrete event simulation modules.
- **Frontend**: React 19 + TypeScript + Vite with keyboard accessibility, responsive breakpoints, and reduced-motion support.
- **CLI**: `./scripts/os-odyssey` (Bash), `./scripts/os-odyssey.cmd` (Batch/CMD), and `backend/odyssey_cli.py` (Python) supporting formatted tables, ASCII Gantt charts, and `--json` scriptable output.

---

## 3. Quickstart & Installation

### Prerequisites
- Python 3.10+ (tested with Python 3.14)
- Node.js 18+ (tested with Node.js v24)
- Git and Bash (or Windows CMD/PowerShell)

### Setup Backend
```bash
cd backend
python -m venv .venv

# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

pip install -r requirements-dev.txt
```

### Setup Frontend
```bash
cd frontend
npm install
npm run build
```

---

## 4. Running the Application

### 1. Launch the Backend API (Port 8000)
```bash
cd backend
# Windows:
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
# Linux/macOS:
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- **API Health Check**: `http://127.0.0.1:8000/api/v1/health`
- **Interactive OpenAPI Docs**: `http://127.0.0.1:8000/docs`

### 2. Launch the Frontend Development Server (Port 5173)
```bash
cd frontend
npm run dev
```
Open **`http://localhost:5173`** in your browser.

---

## 5. Using the CLI

The CLI executes the shared simulation core directly with no browser required:

```bash
# CPU Scheduling Simulation
./scripts/os-odyssey cpu-schedule --algorithm round_robin --quantum 2 --input data/sample-workloads/cpu-basic.json

# Disk Scheduling Simulation (FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK)
./scripts/os-odyssey disk-schedule --input data/sample-workloads/disk-basic.json

# Concurrency Interleaving & Race Condition Simulation
./scripts/os-odyssey sync-run --input data/sample-workloads/sync-basic.json

# Deadlock Banker's Safety Verification
./scripts/os-odyssey deadlock-check --input data/sample-workloads/bankers-basic.json

# Contiguous Memory Allocation
./scripts/os-odyssey memory-alloc --algorithm best_fit --input data/sample-workloads/mem-basic.json

# Page Replacement Simulation
./scripts/os-odyssey page-replacement --algorithm lru --frames 3 --input data/sample-workloads/pages-basic.json

# Safe Linux Kernel Introspection Probe
./scripts/os-odyssey linux-probe --experiment cpu_info

# Retrieve Practice Exam Questions
./scripts/os-odyssey quiz --unit 1 --limit 3

# Multi-Algorithm Benchmark Comparison
./scripts/os-odyssey compare --module disk_scheduling --input data/sample-workloads/disk-basic.json
```

*(On Windows Command Prompt or PowerShell, use `.\scripts\os-odyssey.cmd` in place of `./scripts/os-odyssey`)*.

---

## 6. Running Tests & Acceptance Verification

The automated test suite verifies algorithm correctness, edge-case tie breaks, invariant stability across random permutations, HTTP status contracts, and CLI parity:

```bash
cd backend
.venv\Scripts\python -m pytest tests -v
```
**Current Status**: **354 passed tests in ~3.2 seconds** verifying all 6 simulation engines, REST API routes, error envelopes, and CLI commands.

To test frontend types and production build:
```bash
cd frontend
npm run typecheck
npm run build
```

---

## 7. Submission Documentation

- **[DEMO_SCRIPT.md](DEMO_SCRIPT.md)**: Rehearsed demonstration script with step-by-step instructions for viva and acceptance evaluation.
- **[TECHNICAL_REPORT.md](TECHNICAL_REPORT.md)**: Architectural specifications, algorithmic invariants, mathematical formulations, and evaluation checklist.

---

## 8. Project Team & Contributions

*OS Odyssey* is a collaborative group project developed by a team of four members.

| S. No. | Team Member | University Roll Number | Role |
|:---:|---|:---:|---|
| 1 | *Yashpal* | 2401730026 | *Team Leader* |
| 2 | Hritesh | 2401730052 | Team Member |
| 3 | Mohit Sharma | 2401730011 | Team Member |
| 4 | Kshitiz | 2401730083 | Team Member |
