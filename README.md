# OS Odyssey — Interactive Operating Systems Learning & Experimentation Laboratory

> **Delivery Baseline**: React/TypeScript · Python/FastAPI · Bash CLI · 100% 4-Unit Syllabus Coverage

---

## 1. Overview

**OS Odyssey** is a hybrid, local-first learning laboratory for the four-unit Operating Systems syllabus. Rather than relying on isolated static diagrams or disconnected code snippets, OS Odyssey ties together:
1. **Interactive Simulators & Deep Labs**: Deterministic, replayable discrete-event engines (CPU Scheduling, Memory Allocation, Deadlock Management, Page Replacement, Disk Scheduling).
2. **Comprehensive Syllabus Coverage**: All topics across Units 1–4 indexed with learning objectives, key conceptual insights, and structured study modules.
3. **Multi-Algorithm Comparison Workbench**: Real-time evaluation of competing OS policies on identical deterministic workloads with calculated metrics (turnaround, waiting time, throughput, utilization, context switches).
4. **Unified Dual Interface**: Web interface (React + TypeScript + Vite) and Terminal interface (Bash + Python CLI) consuming the exact same underlying simulation core.
5. **Reproducible Evidence**: Run logging, JSON/CSV data export, and test suite verification.

---

## 2. Architecture & Design Direction

- **Visual Direction**: Warm beige canvas (`#F3F0E8`), rounded off-white panels (`#FBFAF6`), near-black editorial typography (`#111318`), vivid orange accent (`#EF6B3A`), and clear tabular presentation.
- **Backend**: FastAPI + Pydantic v2 + discrete event simulation modules.
- **Frontend**: React 19 + TypeScript + Vite with keyboard accessibility, responsive breakpoints, and reduced-motion support.
- **CLI**: `./scripts/os-odyssey` wrapping `backend/odyssey_cli.py` supporting human-readable formatted tables, ASCII Gantt charts, and `--json` scriptable output.

---

## 3. Quickstart & Installation

### Prerequisites
- Python 3.10+ (tested with 3.14)
- Node.js 18+ (tested with v24)
- Git and Bash (or WSL/PowerShell)

### Setup Backend
```bash
# From repository root:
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
cd ../frontend
npm install
npm run build
```

---

## 4. Running the Application

### 1. Launch the Backend API (Port 8000)
```bash
cd backend
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Health Check: `http://127.0.0.1:8000/api/v1/health`
Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`

### 2. Launch the Frontend Development Server (Port 5173)
```bash
cd frontend
npm run dev
```
Open `http://127.0.0.1:5173` in your browser.

---

## 5. Using the Bash / Python CLI

The CLI executes the shared simulation core directly with no browser required:

```bash
# CPU Scheduling Simulation (FCFS, SJF, SRTF, Round Robin, Priority)
python backend/odyssey_cli.py cpu-schedule --algorithm round_robin --quantum 2 --input data/sample-workloads/cpu-basic.json

# Export API-compatible JSON
python backend/odyssey_cli.py cpu-schedule --input data/sample-workloads/cpu-preemption.json --json

# Run Multi-Algorithm Benchmark Comparison
python backend/odyssey_cli.py compare --input data/sample-workloads/cpu-preemption.json

# Inspect Syllabus Hierarchy
python backend/odyssey_cli.py syllabus --unit 1
```

Or execute via the Bash wrapper:
```bash
./scripts/os-odyssey cpu-schedule --input data/sample-workloads/cpu-basic.json
```

---

## 6. Running Tests & Acceptance Verification

The automated test suite verifies algorithm correctness, edge-case tie breaks, invariant stability across random permutations, and HTTP/CLI contracts:

```bash
cd backend
.venv\Scripts\python -m pytest tests
```
*Current Status: 299 passed tests verifying scheduling correctness, domain invariants, API schemas, and CLI parity.*
