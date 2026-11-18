# Real-Time Scheduling

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Contrast hard real-time systems with soft real-time systems.
- Quantify real-time event latencies: Interrupt Latency and Dispatch Latency.
- Analyze priority-based real-time scheduling algorithms: Rate-Monotonic Scheduling (RMS) and Earliest-Deadline-First (EDF).
- Calculate schedulability bounds using Liu and Layland's theorem.

## B. Real-Time Latencies

```mermaid
flowchart LR
    Event["Real-Time Event Occurs"] --> IntLat["Interrupt Latency
(Hardware interrupt + context save)"]
    IntLat --> DispLat["Dispatch Latency
(Preemption + kernel release + context switch)"]
    DispLat --> Response["Real-Time Task Executes"]
    style IntLat fill:#FEE2E2,stroke:#EF4444
    style DispLat fill:#FFFBEB,stroke:#F59E0B
    style Response fill:#ECFDF5,stroke:#10B981
```

## C. Rate-Monotonic Scheduling (RMS)
- **Policy**: Static priority assignment based on task periodicity.
- **Rule**: Shorter period ($p$) $ightarrow$ Higher priority. Longer period $ightarrow$ Lower priority.
- **Liu & Layland Schedulability Bound**: For $N$ independent periodic tasks with execution times $C_i$ and periods $p_i$, the task set is guaranteed to be schedulable if:
  $$\sum_{i=1}^N rac{C_i}{p_i} \le N (2^{1/N} - 1)$$
  - For $N=1$: Bound = $100\%$.
  - For $N=2$: Bound = $2(2^{1/2} - 1) pprox 82.8\%$.
  - For $N ightarrow \infty$: Bound $ightarrow \ln(2) pprox 69.3\%$.

## D. Earliest-Deadline-First (EDF) Scheduling
- **Policy**: Dynamic priority assignment.
- **Rule**: The task with the closest absolute deadline is assigned the highest priority.
- **Optimality**: Unlike RMS, EDF can theoretically achieve **100% CPU utilization** ($\sum rac{C_i}{p_i} \le 1.0$) for periodic tasks without missing deadlines.
