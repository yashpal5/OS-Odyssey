# Critical Section Problem & Race Conditions

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formally define a **Race Condition** and illustrate it with an atomic assembly read-modify-write trace.
- Dissect the **Critical Section Problem** and explain its three mandatory criteria: Mutual Exclusion, Progress, and Bounded Waiting.
- Study Peterson's Algorithm for two processes and mathematically prove that it satisfies all three criteria.

## B. Formal Definitions
> **Race Condition**: A situation where multiple concurrent threads or processes access and manipulate shared data, and the final outcome depends on the particular order in which execution interleaves.
>
> **Critical Section**: A segment of code in which a process accesses shared resources (such as shared variables, files, or database tables) that must not be concurrently accessed by more than one process.
>
> **Mutual Exclusion**: If process $P_i$ is executing in its critical section, then no other process is allowed to execute in its critical section.
>
> **Progress**: If no process is in its critical section and some processes wish to enter, only those processes not executing in their remainder sections can participate in deciding who enters next, and this selection cannot be postponed indefinitely.
>
> **Bounded Waiting**: There must exist a bound or limit on the number of times that other processes are allowed to enter their critical sections after a process has made a request to enter and before that request is granted (prevents starvation).

## C. The Race Condition: Micro-Step Analysis
Consider a shared variable `counter = 5`.
Two concurrent threads execute `counter++` and `counter--`.
At the machine instruction level:

```nasm
; Thread A: counter++
mov eax, [counter]   ; Step 1: eax = 5
add eax, 1           ; Step 2: eax = 6
mov [counter], eax   ; Step 5: counter = 6 (overwritten!)

; Thread B: counter--
mov ebx, [counter]   ; Step 3: ebx = 5 (reads stale value!)
sub ebx, 1           ; Step 4: ebx = 4
mov [counter], ebx   ; Step 6: counter = 4 (overwrites Thread A!)
```
- **Result**: `counter` ends up as **4**, or if Thread A writes last, **6**. The correct value should have been **5**! One of the updates was completely lost.

```mermaid
sequenceDiagram
    autonumber
    actor TA as Thread A (counter++)
    actor TB as Thread B (counter--)
    participant RAM as Shared Memory: counter = 5

    TA->>RAM: READ counter into Register RA (RA = 5)
    Note over TA: Preempted! Context switch to Thread B
    TB->>RAM: READ counter into Register RB (RB = 5)
    TB->>TB: COMPUTE RB = RB - 1 (RB = 4)
    TB->>RAM: WRITE RB (4) to counter (counter = 4)
    Note over TB: Context switch back to Thread A
    TA->>TA: COMPUTE RA = RA + 1 (RA = 6)
    TA->>RAM: WRITE RA (6) to counter (counter = 6)
    Note over RAM: LOST UPDATE! Final value is 6 instead of 5
```

## D. Peterson's Algorithm for Two Processes
Peterson's algorithm is a software-based solution for two processes ($P_0$ and $P_1$) sharing:
```c
int turn;
boolean flag[2]; // flag[i] = true means Pi is ready to enter
```

### Algorithm Structure for Process $P_i$ (where $j = 1 - i$):
```c
do {
    flag[i] = true;
    turn = j;
    while (flag[j] && turn == j) {
        // Busy wait (do nothing)
    }

    // CRITICAL SECTION
    // ... access shared variables ...

    flag[i] = false;

    // REMAINDER SECTION
} while (true);
```

### Mathematical Proof of Correctness
1. **Mutual Exclusion**: For both $P_0$ and $P_1$ to be in their critical sections simultaneously, `flag[0] == true` and `flag[1] == true`, and `turn == 0` and `turn == 1` simultaneously. But `turn` is a scalar variable and can only hold one value ($0$ or $1$) at any instant. Thus, mutual exclusion is preserved.
2. **Progress**: A process $P_i$ can be blocked only if `flag[j] == true` and `turn == j`. If $P_j$ is not ready, `flag[j] == false`, so $P_i$ enters immediately.
3. **Bounded Waiting**: When $P_j$ exits its critical section, it sets `flag[j] = false`, allowing $P_i$ to enter. Even if $P_j$ immediately tries to re-enter, it sets `turn = i`, giving $P_i$ priority. Thus, $P_i$ waits at most one turn.

## E. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Open the interactive **[Synchronization Lab](/labs/synchronization)** to observe race conditions, micro-step interleavings, and lost updates in real time.
