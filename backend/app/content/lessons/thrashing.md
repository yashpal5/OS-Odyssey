# Thrashing: Causes, Detection & Working-Set Model

## A. Learning Objectives
- Formulate the phenomenon and primary causes of **Thrashing**.
- Analyze the catastrophic collapse of CPU utilization when the degree of multiprogramming is increased beyond system capacity.
- Explain the **Locality Model** of program execution.
- Master the **Working-Set Model** and **Page-Fault Frequency (PFF)** control strategies.

## B. Formal Definition & The Thrashing Spiral
> **Thrashing**: A state in an operating system where the system spends significantly more time servicing page faults and swapping pages back and forth between RAM and secondary storage than executing productive instructions.

```mermaid
flowchart TD
    A["Increase Degree of Multiprogramming"] --> B["Physical Frames Divided into Smaller Quotas"]
    B --> C["Processes Lack Sufficient Frames for Localities"]
    C --> D["Page Fault Rate Climbs Drastically"]
    D --> E["Processes Block in Disk I/O Wait Queue"]
    E --> F["CPU Utilization Drops to Near Zero"]
    F --> G["OS Scheduler Incorrectly Concludes CPU is Idle"]
    G -->|Disaster Feedback Loop| A
```

### Why the Spiral Occurs:
1. The CPU scheduler monitors CPU load.
2. When CPU utilization drops (because all processes are stalled waiting for disk I/O to resolve page faults), the naive scheduler assumes the system is underloaded.
3. It launches *more* concurrent processes, further reducing the frames per process.
4. Page faults surge exponentially, the disk queue becomes completely saturated, and CPU throughput collapses to near zero.

---

## C. The Locality Principle
A process does not reference memory uniformly at random; rather, it adheres to the **Principle of Locality**:
- **Temporal Locality**: If an address is accessed, it will likely be accessed again soon (e.g., tight loop counter, accumulator).
- **Spatial Locality**: If an address is accessed, nearby addresses will likely be accessed soon (e.g., sequential array traversal, consecutive instruction fetch).

A **locality** is a set of pages that are actively used together. If the OS allocates fewer frames than the size of the current locality, the process **will thrash**.

---

## D. Working-Set Model (Peter Denning)
The Working-Set Model tracks the dynamic memory locality of each process using a sliding window parameter $\Delta$ (Working-Set Window).

1. **Definition**: The **Working Set** $WS_i(t)$ of process $P_i$ at time $t$ is the set of distinct pages referenced in the most recent $\Delta$ page references.
2. **Working Set Size ($WSS_i$)**: The number of unique pages in $WS_i(t)$.
3. **Total Memory Demand**:
   $$D = \sum_{i=1}^n WSS_i$$
4. **Thrashing Prevention Condition**:
   - If $D > m$ (total physical frames available), **thrashing is inevitable**.
   - **OS Action**: When $D > m$, the OS **suspends (swaps out)** an entire process, releasing all its frames to remaining processes until $D \le m$.

```mermaid
flowchart LR
    subgraph References["Reference String Stream"]
        R["... 2 6 1 5 7 7 7 7 5 1"]
    end
    subgraph Window["Sliding Window Delta = 10"]
        W["{ 1, 2, 5, 6, 7 }"]
    end
    References --> Window
    Window --> Calc["WSS = 5 frames needed"]
```

---

## E. Page-Fault Frequency (PFF) Strategy
A direct, lightweight alternative to tracking the working set window:
- Establish an **Upper Bound** and a **Lower Bound** on the page fault rate.
- If Page Fault Rate $>$ Upper Threshold: The process is thrashing $\rightarrow$ **Allocate more frames**.
- If Page Fault Rate $<$ Lower Threshold: The process has excess memory $\rightarrow$ **Reclaim unused frames**.

```mermaid
xychart-beta
    title "CPU Utilization vs Degree of Multiprogramming"
    x-axis ["Low", "Moderate", "Optimal", "High", "Excessive (Thrashing)"]
    y-axis "CPU Utilization (%)" 0 --> 100
    line [15, 60, 92, 40, 5]
```

## F. Exam Preparation Checklist
1. *What causes thrashing in an operating system?*
   - Occurs when total working-set demands of all running processes exceed total physical RAM ($D > m$).
2. *How does the Working-Set Model prevent thrashing?*
   - By ensuring a process is only scheduled if its entire working set fits into RAM. If total demand exceeds capacity, low-priority processes are temporarily suspended.
