# Types of Operating Systems

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Understand the historical evolution of operating systems from early serial processing to distributed and real-time architectures.
- Identify the core characteristics, operational mechanics, and trade-offs of Batch, Multiprogrammed, Time-Sharing, Real-Time, Distributed, Clustered, and Embedded operating systems.
- Explain the significance of CPU utilization, response time, turnaround time, and fairness across different operating system paradigms.
- Solve exam-level comparison questions and distinguish between hard real-time and soft real-time constraints.

## B. Introduction
An **Operating System (OS)** acts as an intermediary between user applications and computer hardware. Historically, computing hardware was astronomically expensive, requiring systems to maximize hardware efficiency. As hardware evolved from mainframes to multi-core personal computers and embedded microcontrollers, operating system architectures diverged to satisfy distinct performance metrics: high throughput for batch workloads, sub-second interactive response for personal computing, deterministic latency for industrial automation, and fault-tolerant scalability for cloud data centers.

Understanding the various types of operating systems reveals how scheduling, memory protection, and resource allocation policies are tailored to specific computational environments.

## C. Formal Definition
> **Operating System**: A system software program that manages computer hardware, software resources, and provides common services for computer programs.
>
> **Batch Operating System**: An OS where jobs with similar requirements are grouped into batches by an operator and executed sequentially on the computer without interactive user intervention.
>
> **Multiprogrammed Operating System**: An OS that keeps several jobs in main memory simultaneously, switching the CPU to another job whenever the current job executes an I/O operation, thereby maximizing CPU utilization.
>
> **Time-Sharing (Multitasking) Operating System**: A logical extension of multiprogramming where the CPU executes multiple jobs by rapidly switching among them using a fixed time slice (quantum), providing each user with an illusion of interactive dedicated access.
>
> **Real-Time Operating System (RTOS)**: An operating system designed to execute processes and respond to input events within rigid, well-defined real-time deadlines.

## D. Explanation in Simple Language
Think of an operating system as the manager of a shared workshop:
1. **Batch System**: Workers drop their projects into an intake tray. The supervisor sorts similar jobs (e.g., all wood-cutting jobs together) and feeds them into the machine one after another. No worker is allowed inside the workshop while the machine runs.
2. **Multiprogramming**: While the machine is waiting for glue to dry on Job A (an I/O wait), the supervisor immediately starts cutting wood for Job B. The machine is never left sitting idle.
3. **Time-Sharing (Multitasking)**: The supervisor rotates among workers every 10 seconds. Each worker gets a quick turn at the bench, making it feel like everyone is working at the same time.
4. **Real-Time System**: An automated emergency fire suppression valve. If smoke is detected, the valve **must** trigger within exactly 20 milliseconds; a delay of 5 seconds is considered a catastrophic total system failure.

## E. Detailed Working & Mechanics

### 1. Batch Operating Systems
- **Mechanism**: Users submit programs on punch cards or magnetic tapes to a human operator. The operator sorts jobs with similar compilers/interpreters into batches (e.g., all FORTRAN jobs) and loads them into a card reader.
- **Resident Monitor**: A rudimentary software supervisor permanently resident in low memory. When Job 1 finishes, the monitor automatically loads Job 2 via JCL (Job Control Language).
- **Bottleneck**: The CPU remains completely idle while mechanical card readers and tape drives read or write data.

### 2. Multiprogramming Systems
- **Mechanism**: Multiple jobs reside simultaneously in partitioned physical memory. The OS maintains a job pool on secondary storage.
- **Execution Flow**:
  1. CPU dispatches Job 1.
  2. Job 1 initiates a disk read operation.
  3. Instead of spinning idle, the OS context-switches the CPU to Job 2.
  4. When Job 2 requests printer output, the CPU switches to Job 3.
  5. When Job 1's disk read completes, it becomes eligible to run again.
- **Prerequisites**: Memory management (partitioning, protection) and CPU scheduling algorithms.

### 3. Time-Sharing (Multitasking) Systems
- **Mechanism**: Uses preemptive CPU scheduling with a hardware timer interrupt.
- **Time Slice (Quantum)**: Each active process is assigned a small duration (typically 10ms to 100ms).
- **Interactive Multi-Access**: Multiple users interact with the system simultaneously via terminals. Response time is typically under 1 second.

### 4. Real-Time Operating Systems (RTOS)
- **Hard Real-Time**: Missing a deadline causes critical system failure (e.g., cardiac pacemakers, missile guidance, nuclear plant sensors). Secondary storage is minimized; memory is locked (no paging delays).
- **Soft Real-Time**: Deadlines are prioritized, but missing a deadline merely degrades quality of service without system destruction (e.g., live video streaming, multiplayer gaming).

## F. Architecture & Visual Diagrams

```mermaid
flowchart TD
    subgraph Batch["Batch OS (Sequential)"]
        B1["Job 1"] --> B2["Job 2"] --> B3["Job 3"]
        style B1 fill:#FFF4ED,stroke:#EF6B3A
        style B2 fill:#FFF4ED,stroke:#EF6B3A
        style B3 fill:#FFF4ED,stroke:#EF6B3A
    end

    subgraph Multiprogramming["Multiprogramming (Overlap CPU & I/O)"]
        M1["Job 1 (I/O Wait)"] -.->|Switch CPU| M2["Job 2 (CPU Running)"]
        M2 -.->|I/O Request| M3["Job 3 (CPU Running)"]
        style M1 fill:#EFF6FF,stroke:#2563EB
        style M2 fill:#ECFDF5,stroke:#10B981
        style M3 fill:#ECFDF5,stroke:#10B981
    end

    subgraph TimeSharing["Time-Sharing (Preemptive Quantum)"]
        T1["Process A (10ms)"] --> T2["Process B (10ms)"] --> T3["Process C (10ms)"] --> T1
        style T1 fill:#FFFBEB,stroke:#F59E0B
        style T2 fill:#FFFBEB,stroke:#F59E0B
        style T3 fill:#FFFBEB,stroke:#F59E0B
    end
```

## G. Real-Life Example
- **Batch Processing**: Monthly payroll calculation or credit card bank statement generation. Hundreds of thousands of customer records are processed together overnight without human interaction.
- **Time-Sharing**: Modern Unix/Linux multi-user servers where dozens of developers connect over SSH, editing files and compiling code concurrently on a shared machine.
- **Hard Real-Time**: Anti-lock Braking System (ABS) in automobiles. When a wheel slip is detected, braking pressure must be modulated hundreds of times per second.

## H. Technical Example
In Linux (a time-sharing OS), the Completely Fair Scheduler (CFS) divides CPU time among running processes using `vruntime` (virtual runtime). If Process A and Process B are running, a hardware timer triggers an interrupt every few milliseconds (`CONFIG_HZ`), invoking the kernel dispatcher to switch execution context between Process A and Process B.

## I. Worked Example: Multiprogramming Efficiency Calculation
**Problem**: Consider two jobs, Job A and Job B.
- Job A requires 50ms of CPU computation followed by 100ms of I/O.
- Job B requires 60ms of CPU computation followed by 80ms of I/O.
Compute the total makespan and CPU utilization under:
1. A uniprogrammed (sequential batch) system.
2. A multiprogrammed system with concurrent I/O overlap.

**Step-by-Step Solution**:
1. **Uniprogrammed Execution**:
   - Job A: 50ms CPU + 100ms I/O = 150ms.
   - Job B starts only after Job A completes: 60ms CPU + 80ms I/O = 140ms.
   - Total Elapsed Time = $150ms + 140ms = 290ms$.
   - Total CPU Busy Time = $50ms + 60ms = 110ms$.
   - $	ext{CPU Utilization} = rac{110ms}{290ms} 	imes 100\% = \mathbf{37.93\%}$.

2. **Multiprogrammed Execution**:
   - Time 0ms to 50ms: Job A executes on CPU (Job A CPU finished, starts 100ms I/O until t=150ms).
   - Time 50ms to 110ms: Job B immediately executes on CPU (Job B CPU finished, starts 80ms I/O until t=190ms).
   - Time 110ms to 150ms: Both jobs are performing I/O. CPU is idle.
   - Time 150ms: Job A I/O finishes.
   - Time 190ms: Job B I/O finishes.
   - Total Elapsed Time = $190ms$.
   - Total CPU Busy Time = $110ms$.
   - $	ext{CPU Utilization} = rac{110ms}{190ms} 	imes 100\% = \mathbf{57.89\%}$.
   - **Conclusion**: Multiprogramming reduced the elapsed completion time from 290ms to 190ms and increased CPU utilization from 37.9% to 57.9%.

## J. Advantages and Disadvantages

| Operating System Type | Primary Advantages | Primary Disadvantages |
|---|---|---|
| **Batch OS** | High throughput for large repetitive jobs; minimal operator overhead during run. | No user interaction; high turnaround time; CPU sits idle during I/O. |
| **Multiprogrammed OS** | High CPU utilization; overlapping of CPU and I/O operations across jobs. | Complex memory management required; no guaranteed interactive response time. |
| **Time-Sharing OS** | Rapid response time (<1s); shared resources among interactive users; reduced CPU idle time. | Complex process scheduling; security/isolation concerns; thrashing risk under heavy load. |
| **Hard RTOS** | Guaranteed deterministic deadlines; highly reliable and predictable response. | Inflexible; cannot run general-purpose software; complex programming algorithms. |
| **Distributed OS** | Resource sharing over network; fault tolerance; high computational capacity. | Complex communication protocols; network latency overhead; distributed deadlock risks. |

## K. Important Distinctions

### Comparison: Multiprogramming vs Multitasking vs Multiprocessing

| Feature | Multiprogramming | Multitasking (Time-Sharing) | Multiprocessing |
|---|---|---|---|
| **Number of CPUs** | Single CPU | Single CPU | Multiple physical CPUs / Cores |
| **Core Objective** | Maximize CPU utilization | Minimize user response time | Maximize throughput and parallel speedup |
| **Preemption** | Non-preemptive (switches on I/O wait) | Preemptive (switches on timer slice/quantum) | True physical parallel execution |
| **User Interaction** | Minimal or none | Highly interactive | Varies depending on OS configuration |

## L. University Exam Preparation

### Important Exam Points
- **Spooling** (Simultaneous Peripheral Operations On-Line): Uses a disk buffer as a large queue to decouple fast CPU execution from slow peripheral devices (such as card readers and printers).
- Understand why time-sharing requires hardware timer support (to prevent rogue user programs from monopolizing the CPU).
- Distinguish between **Turnaround Time** (submission to completion) and **Response Time** (submission to first response).

### Frequently Asked University Questions
1. *Explain the difference between Multiprogramming and Time-Sharing systems. What hardware features are essential for each?* [5 Marks]
2. *Define Real-Time Operating Systems. Distinguish between Hard Real-Time and Soft Real-Time systems with suitable examples.* [5 Marks]
3. *What is Spooling? How does it differ from Buffering?* [5 Marks]

### Common Student Mistakes
- Equating Multitasking with Multiprocessing: Multitasking requires only a single CPU switching via rapid time slicing; multiprocessing requires physical multiple processors or processor cores.
- Thinking that Real-Time means "ultra-fast": An RTOS is about **predictability and determinism of deadlines**, not necessarily raw clock frequency.

## M. Quick Revision & Formulas
- **CPU Utilization Formula**: $U = rac{\sum 	ext{Burst Times}}{	ext{Makespan}} 	imes 100\%$
- **Degree of Multiprogramming**: The number of processes currently maintained in physical memory.
- **Key Takeaways**: Batch systems maximize sequential throughput; multiprogramming overlaps CPU and I/O; time-sharing guarantees interactive multi-user access; RTOS guarantees deterministic response deadlines.
