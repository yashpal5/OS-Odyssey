# Multiprocessor Scheduling

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Understand the architectural challenges of scheduling on systems with multiple physical CPUs and multi-core processors.
- Contrast Asymmetric Multiprocessing (AMP) with Symmetric Multiprocessing (SMP).
- Explain Processor Affinity (Soft vs Hard) and Memory Locality (NUMA architectures).
- Analyze Load Balancing strategies: Push Migration vs Pull Migration.

## B. Concepts & Architecture

### 1. Asymmetric vs Symmetric Multiprocessing
- **Asymmetric Multiprocessing (AMP)**: One master processor handles all OS scheduling, I/O processing, and system tasks; slave processors execute only user application code. Simple architecture, but master CPU is a single point of failure and bottleneck.
- **Symmetric Multiprocessing (SMP)**: Each processor core is self-scheduling. All processors share a common ready queue or each has its own private ready queue. Standard in modern operating systems (Linux, Windows, macOS).

```mermaid
flowchart TD
    subgraph SharedQueue["Shared Ready Queue (Lock Contention)"]
        SQ["Global Ready Queue"] --> Core1["CPU Core 0"]
        SQ --> Core2["CPU Core 1"]
        style SQ fill:#FEE2E2,stroke:#EF4444
    end

    subgraph PrivateQueue["Per-Core Queues (Modern SMP)"]
        Q0["Queue 0"] --> C0["CPU Core 0"]
        Q1["Queue 1"] --> C1["CPU Core 1"]
        style Q0 fill:#EFF6FF,stroke:#2563EB
        style Q1 fill:#EFF6FF,stroke:#2563EB
    end
```

### 2. Processor Affinity
When a process executes on Core 0, its data fills Core 0's high-speed hardware cache. If the process is moved to Core 1, all cached data must be invalidated and re-fetched from main memory.
- **Soft Affinity**: The OS attempts to keep a process on the same core, but will migrate it if load imbalance occurs.
- **Hard Affinity**: A process explicitly pins itself to a specific set of cores using system calls (e.g., `sched_setaffinity()` in Linux).

### 3. Load Balancing: Push vs Pull Migration
- **Push Migration**: A periodic kernel task inspects per-core queue lengths. If one core is overloaded, it pushes processes to idle cores.
- **Pull Migration**: An idle processor actively pulls waiting processes from the queue of a busy processor.
