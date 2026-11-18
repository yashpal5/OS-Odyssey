# CPU Scheduling Algorithms

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Explain the role of the CPU Scheduler and Dispatcher in managing the ready queue.
- Define and compute the six core scheduling metrics: Arrival Time ($AT$), Burst Time ($BT$), Completion Time ($CT$), Turnaround Time ($TAT$), Waiting Time ($WT$), and Response Time ($RT$).
- Master the mechanics of FCFS, SJF (Non-preemptive), SRTF (Preemptive SJF), Priority (Preemptive & Non-preemptive), and Round Robin (RR).
- Solve complete university numerical problems with step-by-step Gantt charts, showing every calculation explicitly.
- Identify the Convoy Effect, Priority Inversion, Starvation, and the Aging technique.

## B. Core Concepts & Definitions
> **CPU Scheduling**: The operating system process of selecting one ready process from memory and allocating a CPU core to it.
>
> **Dispatcher**: The kernel module that actually gives control of the CPU to the process selected by the scheduler. Its responsibilities include context switching, switching to user mode, and jumping to the proper location in the user program.
>
> **Dispatch Latency**: The time required for the dispatcher to stop one process and start another running.
>
> **Preemptive Scheduling**: A scheduling policy where the OS can interrupt a currently running process before its CPU burst finishes (triggered by timer ticks or higher-priority arrivals).
>
> **Non-Preemptive Scheduling**: A scheduling policy where once a process gains the CPU, it retains it until it voluntarily terminates or blocks for I/O.

## C. CPU Scheduling Criteria & Formulas

1. **Turnaround Time ($TAT$)**: Total elapsed time from process submission to its completion:
   $$TAT = CT - AT$$
2. **Waiting Time ($WT$)**: Total time a process spends waiting in the ready queue:
   $$WT = TAT - BT$$
3. **Response Time ($RT$)**: Elapsed time from process submission to its very first execution on the CPU:
   $$RT = 	ext{First CPU Allocation Time} - AT$$
4. **Average Waiting Time ($ar{W}$)**: $ar{W} = rac{\sum_{i=1}^N WT_i}{N}$
5. **Average Turnaround Time ($ar{T}$)**: $ar{T} = rac{\sum_{i=1}^N TAT_i}{N}$
6. **CPU Utilization**: Percentage of time the CPU is actively performing useful computation:
   $$U = rac{\sum BT_i}{	ext{Makespan}} 	imes 100\%$$
7. **Throughput**: Number of processes completed per unit time: $\Theta = rac{N}{	ext{Makespan}}$

## D. Overview of Key Scheduling Algorithms

### 1. First-Come, First-Served (FCFS)
- **Policy**: Non-preemptive. The process that requests the CPU first is allocated the CPU first (FIFO queue).
- **Major Pitfall**: **Convoy Effect**. If a heavy CPU-bound process with a huge burst time arrives first, all short I/O-bound processes are forced to wait behind it, resulting in poor CPU and device utilization and high average waiting times.

### 2. Shortest Job First (SJF)
- **Policy**: Associates each process with the length of its next CPU burst. The process with the smallest CPU burst is allocated the CPU.
- **Optimality**: Provably optimal for minimizing average waiting time among non-preemptive algorithms.
- **Challenge**: Difficult to implement in general-purpose operating systems because the exact future CPU burst length cannot be known in advance (estimated using exponential smoothing: $	au_{n+1} = lpha t_n + (1-lpha)	au_n$).

### 3. Shortest Remaining Time First (SRTF)
- **Policy**: Preemptive version of SJF. When a new process arrives with a remaining CPU burst shorter than the currently running process's remaining burst, the running process is preempted.

### 4. Priority Scheduling
- **Policy**: A priority number is assigned to each process. The CPU is allocated to the process with the highest priority (conventions vary: in UNIX, lower number = higher priority).
- **Major Pitfall**: **Starvation (Indefinite Blocking)**. Low-priority processes may wait forever if a steady stream of higher-priority processes enters the system.
- **Solution**: **Aging**. Gradually increasing the priority of processes that wait in the system for long periods.

### 5. Round Robin (RR)
- **Policy**: Preemptive scheduling designed for time-sharing. The ready queue is treated as a circular FIFO queue. Each process is allocated the CPU for a small time slice called a **Time Quantum** ($q$).
- If $q ightarrow \infty$, Round Robin degenerates into FCFS.
- If $q ightarrow 0$, context switch overhead dominates and the machine thrashes. A rule of thumb is that 80% of CPU bursts should be shorter than the time quantum.

## E. Worked Numerical Problem 1: FCFS vs SJF vs Round Robin

Consider five processes arriving at the times indicated:

| Process | Arrival Time ($AT$) | Burst Time ($BT$) |
|---|---|---|
| $P_1$ | 0 | 4 |
| $P_2$ | 1 | 3 |
| $P_3$ | 2 | 1 |
| $P_4$ | 3 | 2 |
| $P_5$ | 4 | 5 |

### Case A: FCFS Scheduling
Processes execute strictly in arrival order: $P_1 ightarrow P_2 ightarrow P_3 ightarrow P_4 ightarrow P_5$.

**Gantt Chart**:
```
|  P1  |  P2  | P3 |  P4  |   P5   |
0      4      7    8      10       15
```

**Calculation Table**:
| Process | $AT$ | $BT$ | $CT$ | $TAT = CT - AT$ | $WT = TAT - BT$ | $RT$ |
|---|---|---|---|---|---|---|
| $P_1$ | 0 | 4 | 4 | $4 - 0 = 4$ | $4 - 4 = 0$ | $0 - 0 = 0$ |
| $P_2$ | 1 | 3 | 7 | $7 - 1 = 6$ | $6 - 3 = 3$ | $4 - 1 = 3$ |
| $P_3$ | 2 | 1 | 8 | $8 - 2 = 6$ | $6 - 1 = 5$ | $7 - 2 = 5$ |
| $P_4$ | 3 | 2 | 10 | $10 - 3 = 7$ | $7 - 2 = 5$ | $8 - 3 = 5$ |
| $P_5$ | 4 | 5 | 15 | $15 - 4 = 11$ | $11 - 5 = 6$ | $10 - 4 = 6$ |

- **Total Turnaround Time**: $4 + 6 + 6 + 7 + 11 = 34$
- **Average Turnaround Time ($ar{T}$)**: $rac{34}{5} = \mathbf{6.80}$
- **Total Waiting Time**: $0 + 3 + 5 + 5 + 6 = 19$
- **Average Waiting Time ($ar{W}$)**: $rac{19}{5} = \mathbf{3.80}$

---

### Case B: Shortest Remaining Time First (SRTF - Preemptive)
Step-by-step preemption trace:
- **$t = 0$**: Only $P_1$ (burst 4) is present. $P_1$ executes.
- **$t = 1$**: $P_2$ arrives with burst 3. $P_1$ has remaining burst $4 - 1 = 3$. Tie goes to currently running $P_1$. $P_1$ continues.
- **$t = 2$**: $P_3$ arrives with burst 1. $P_1$ remaining = 2. Since $1 < 2$, **$P_1$ is preempted**! $P_3$ executes.
- **$t = 3$**: $P_3$ finishes ($CT = 3$). $P_4$ arrives with burst 2. Ready queue has $P_1$ (rem 2), $P_2$ (rem 3), $P_4$ (rem 2). Tie between $P_1$ and $P_4$ goes to earlier arrival $P_1$. $P_1$ executes.
- **$t = 4$**: $P_5$ arrives with burst 5. $P_1$ remaining = 1. $P_1$ continues.
- **$t = 5$**: $P_1$ finishes ($CT = 5$). Shortest in ready queue is $P_4$ (burst 2). $P_4$ executes until $t = 7$ ($CT = 7$).
- **$t = 7$**: $P_2$ (burst 3) executes until $t = 10$ ($CT = 10$).
- **$t = 10$**: $P_5$ (burst 5) executes until $t = 15$ ($CT = 15$).

**Gantt Chart**:
```
| P1 | P3 |  P1  |  P4  |  P2  |   P5   |
0    2    3      5      7      10       15
```

**Calculation Table**:
| Process | $AT$ | $BT$ | $CT$ | $TAT = CT - AT$ | $WT = TAT - BT$ | $RT$ |
|---|---|---|---|---|---|---|
| $P_1$ | 0 | 4 | 5 | $5 - 0 = 5$ | $5 - 4 = 1$ | $0 - 0 = 0$ |
| $P_2$ | 1 | 3 | 10 | $10 - 1 = 9$ | $9 - 3 = 6$ | $7 - 1 = 6$ |
| $P_3$ | 2 | 1 | 3 | $3 - 2 = 1$ | $1 - 1 = 0$ | $2 - 2 = 0$ |
| $P_4$ | 3 | 2 | 7 | $7 - 3 = 4$ | $4 - 2 = 2$ | $5 - 3 = 2$ |
| $P_5$ | 4 | 5 | 15 | $15 - 4 = 11$ | $11 - 5 = 6$ | $10 - 4 = 6$ |

- **Total Turnaround Time**: $5 + 9 + 1 + 4 + 11 = 30$
- **Average Turnaround Time ($ar{T}$)**: $rac{30}{5} = \mathbf{6.00}$
- **Total Waiting Time**: $1 + 6 + 0 + 2 + 6 = 15$
- **Average Waiting Time ($ar{W}$)**: $rac{15}{5} = \mathbf{3.00}$
- **Comparison**: SRTF reduced average waiting time from 3.80 to 3.00.

## F. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Open the interactive **[CPU Scheduling Lab](/labs/cpu-scheduling)** to run FCFS, SJF, SRTF, Priority, and Round Robin on custom process queues with instant Gantt replay.
