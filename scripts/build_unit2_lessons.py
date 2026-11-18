"""Generate deep theoretical lessons for Unit 2 based on professor's notes.
Topics:
1. thread-models
2. precedence-graph
3. fork-join
4. ipc
5. critical-section
6. synchronization-hardware
7. semaphores
8. classical-problems
9. monitors
10. deadlock-characterization
11. deadlock-strategies
12. bankers-algorithm
13. deadlock-detection
14. address-binding
15. swapping
16. contiguous-allocation
17. paging
18. segmentation
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LESSONS_DIR = os.path.join(BASE_DIR, "backend", "app", "content", "lessons")
os.makedirs(LESSONS_DIR, exist_ok=True)

LESSONS_U2 = {}

LESSONS_U2["thread-models"] = r"""# Multithreading Models

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Differentiate between User-Level Threads (ULT) and Kernel-Level Threads (KLT).
- Evaluate the three multithreading models: Many-to-One, One-to-One, and Many-to-Many.
- Explain the role of Lightweight Processes (LWP) and thread libraries (POSIX Pthreads, Win32 threads).
- Understand why modern general-purpose operating systems adopted the One-to-One threading model.

## B. Formal Definitions
> **User-Level Threads (ULT)**: Threads managed entirely by user-space thread runtime libraries without direct operating system kernel awareness or support.
>
> **Kernel-Level Threads (KLT)**: Threads managed directly by the operating system kernel, which performs thread creation, scheduling, and context switching in kernel space.
>
> **Lightweight Process (LWP)**: An intermediate virtual processor data structure positioned between user-level threads and kernel-level threads in many-to-many threading implementations.

## C. Explanation in Simple Language
Think of workers and managerial contracts:
1. **Many-to-One Model**: A company contracts 5 freelance workers (User Threads), but the government only recognizes 1 official contractor license (1 Kernel Thread). The 5 workers can switch tasks among themselves very fast in their office. However, if any single worker has to wait in line at the post office (blocking system call), all 5 workers are completely blocked from doing any work!
2. **One-to-One Model**: Every single worker has their own official government contractor license. If Worker 1 is waiting at the post office, Worker 2, 3, 4, and 5 can continue working on separate construction sites (multicore CPUs) without interruption.
3. **Many-to-Many Model**: The company has 10 workers sharing 4 official supervisor licenses, dynamically assigning whichever worker is ready to an available supervisor.

## D. Detailed Comparison of Multithreading Models

```mermaid
flowchart TD
    subgraph ManyToOne["Many-to-One Model (Green Threads)"]
        U1["User Thread 1"] --> K1["Single Kernel Thread"]
        U2["User Thread 2"] --> K1
        U3["User Thread 3"] --> K1
        K1 --> CPU1["CPU Core"]
        style K1 fill:#FEE2E2,stroke:#EF4444
    end

    subgraph OneToOne["One-to-One Model (Linux / Windows)"]
        U4["User Thread 1"] --> K2["Kernel Thread 1"] --> CPU2["CPU Core 0"]
        U5["User Thread 2"] --> K3["Kernel Thread 2"] --> CPU3["CPU Core 1"]
        style K2 fill:#ECFDF5,stroke:#10B981
        style K3 fill:#ECFDF5,stroke:#10B981
    end

    subgraph ManyToMany["Many-to-Many Model (Two-Level)"]
        U6["User Thread 1"] --> LWP1["LWP 1"] --> K4["Kernel Thread"]
        U7["User Thread 2"] --> LWP1
        U8["User Thread 3"] --> LWP2["LWP 2"] --> K5["Kernel Thread"]
        style LWP1 fill:#EFF6FF,stroke:#2563EB
        style LWP2 fill:#EFF6FF,stroke:#2563EB
    end
```

### Detailed Mechanics
1. **Many-to-One Model**:
   - *Advantages*: Thread management is performed in user space by thread library functions (`setjmp`/`longjmp`), making thread creation and context switching extremely fast.
   - *Fatal Flaws*: If a user thread executes a blocking system call (e.g., `read()`), the entire process blocks because the kernel only sees one thread. Furthermore, peer user threads cannot execute in parallel across multiple CPU cores.
2. **One-to-One Model**:
   - *Advantages*: True multicore parallelism. If one thread blocks, other threads continue execution on other cores without disruption.
   - *Trade-off*: Creating a user thread requires creating an associated kernel thread (`clone()` in Linux), which consumes kernel memory. Modern OSs limit the maximum number of threads per user to avoid kernel resource exhaustion.
3. **Many-to-Many Model**:
   - Multiplexes $M$ user threads over $N$ kernel threads ($M \ge N$).
   - High complexity in scheduling and signal delivery; largely superseded by highly optimized One-to-One models in Linux NPTL (Native POSIX Thread Library).

## E. Comparison Table: ULT vs KLT

| Characteristic | User-Level Threads (ULT) | Kernel-Level Threads (KLT) |
|---|---|---|
| **Created & Managed By** | User-level runtime library | Operating system kernel |
| **Kernel Awareness** | Kernel is completely unaware of individual threads | Kernel maintains a Thread Control Block (TCB) for each thread |
| **Context Switch Speed** | Ultra-fast (no mode switch to Ring 0) | Slower (requires mode switch and kernel context switch) |
| **Blocking System Call** | Entire process blocks if one thread blocks | Only the calling thread blocks; others continue running |
| **Multiprocessor Speedup**| Cannot run across multiple physical CPU cores | Executes in parallel across multiple physical CPU cores |
| **Examples** | GNU Portable Threads, Green Threads | Linux NPTL, Windows threads, Solaris threads |

## F. University Exam Preparation
- **Exam Question**: *Compare User-Level Threads and Kernel-Level Threads. Explain the Many-to-One, One-to-One, and Many-to-Many threading models with diagrams.* [8 Marks]
- **Key Mistake**: Forgetting that in the Many-to-One model, multiprocessor hardware provides **zero** performance speedup because the single kernel thread can only occupy one CPU core at any instant.
"""

LESSONS_U2["precedence-graph"] = r"""# Precedence Graphs

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Define a Precedence Graph as a Directed Acyclic Graph (DAG) for concurrent task scheduling.
- Apply Bernstein's Conditions to determine whether two program statements can execute concurrently without data races.
- Construct precedence graphs from procedural statement sequences.

## B. Concepts & Formal Definitions
> **Precedence Graph**: A directed acyclic graph $G = (V, E)$ whose nodes $V = \{S_1, S_2, \dots, S_n\}$ represent computational statements and whose directed edges $(S_i, S_j) \in E$ signify that statement $S_i$ must complete execution before statement $S_j$ can begin.
>
> **Bernstein's Conditions**: Let $I(S_i)$ be the set of variables read by statement $S_i$ (Read Set / Input Set), and let $O(S_i)$ be the set of variables written or updated by statement $S_i$ (Write Set / Output Set). Statements $S_1$ and $S_2$ can execute concurrently and yield deterministic results if and only if:
> 1. $I(S_1) \cap O(S_2) = \emptyset$ (No Read-After-Write conflict)
> 2. $O(S_1) \cap I(S_2) = \emptyset$ (No Write-After-Read conflict)
> 3. $O(S_1) \cap O(S_2) = \emptyset$ (No Write-After-Write conflict)

## C. Worked Example: Precedence Graph Construction

Consider the following program statements:
- $S_1: a = x + y$
- $S_2: b = z + 1$
- $S_3: c = a - b$
- $S_4: w = c + 1$

Let us analyze the Input and Output sets:
- $I(S_1) = \{x, y\}$, $O(S_1) = \{a\}$
- $I(S_2) = \{z\}$, $O(S_2) = \{b\}$
- $I(S_3) = \{a, b\}$, $O(S_3) = \{c\}$
- $I(S_4) = \{c\}$, $O(S_4) = \{w\}$

Testing $S_1$ and $S_2$ with Bernstein's Conditions:
1. $I(S_1) \cap O(S_2) = \{x, y\} \cap \{b\} = \emptyset$
2. $O(S_1) \cap I(S_2) = \{a\} \cap \{z\} = \emptyset$
3. $O(S_1) \cap O(S_2) = \{a\} \cap \{b\} = \emptyset$
- All three conditions hold! Therefore, **$S_1$ and $S_2$ can execute concurrently in parallel**.
- However, $S_3$ requires inputs $a$ and $b$, which are outputs of $S_1$ and $S_2$. Thus, $S_3$ has incoming edges from both $S_1$ and $S_2$.
- $S_4$ requires $c$ from $S_3$. Thus, $S_4$ has an incoming edge from $S_3$.

```mermaid
flowchart TD
    S1["S1: a = x + y"] --> S3["S3: c = a - b"]
    S2["S2: b = z + 1"] --> S3
    S3 --> S4["S4: w = c + 1"]
    style S1 fill:#ECFDF5,stroke:#10B981
    style S2 fill:#ECFDF5,stroke:#10B981
    style S3 fill:#EFF6FF,stroke:#2563EB
    style S4 fill:#FFFBEB,stroke:#F59E0B
```

## D. Exam Preparation
- **Exam Question**: *State Bernstein's conditions for concurrency. Draw the precedence graph for the statements: $S_1: a = x + y; S_2: b = a * 2; S_3: c = a + 3; S_4: d = b + c$.* [6 Marks]
  - $S_1$ must run first. $S_2$ and $S_3$ can run concurrently after $S_1$. $S_4$ runs after both $S_2$ and $S_3$ finish.
"""

LESSONS_U2["fork-join"] = r"""# Fork–Join and Cobegin–Coend

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand language-level and primitive concurrency constructs: `fork`, `join`, and `cobegin`/`coend`.
- Trace thread branching and synchronization joins.
- Map high-level structured concurrency blocks to precedence graphs.

## B. Concepts & Mechanisms
1. **Fork–Join Primitive**:
   - `fork <label>`: Spawns a concurrent execution path starting at `<label>` while the original execution continues at the following instruction.
   - `join <count>`: Recombines concurrent execution paths. A counter tracks how many execution threads have reached the join. The first $count - 1$ threads terminate or block; the final thread resets the count and continues execution past the join.
2. **Cobegin / Coend (Parbegin / Parend)**:
   - A structured programming construct where all statements enclosed between `cobegin` and `coend` execute concurrently.
   - Execution past `coend` only resumes when **all** concurrent statements have finished.

```mermaid
flowchart TD
    Start["Main Execution Path"] --> Fork["fork / cobegin"]
    Fork --> BranchA["Branch A (Worker 1)"]
    Fork --> BranchB["Branch B (Worker 2)"]
    BranchA --> Join["join / coend"]
    BranchB --> Join
    Join --> Next["Sequential Continuation"]
    style Fork fill:#ECFDF5,stroke:#10B981
    style Join fill:#FFF4ED,stroke:#EF6B3A
```

## C. Exam Point
In Unix systems, `fork()` creates an exact duplicate child process, while `wait()` or `waitpid()` serves as the `join` synchronization primitive.
"""

LESSONS_U2["ipc"] = r"""# Inter-Process Communication (IPC)

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand the necessity for Inter-Process Communication among cooperating processes.
- Analyze the two primary IPC models: Shared Memory vs Message Passing.
- Differentiate direct vs indirect message passing and blocking vs non-blocking synchronization.
- Implement Unix pipes, FIFOs, and shared memory segments.

## B. Core Concepts & Definitions
> **Inter-Process Communication (IPC)**: Mechanisms provided by the operating system that allow processes to communicate and synchronize their actions without sharing a common physical address space.
>
> **Direct Communication**: Each process that wants to communicate must explicitly name the recipient or sender (e.g., `send(P, message)`, `receive(Q, message)`).
>
> **Indirect Communication**: Messages are sent to and received from shared mailboxes or ports (e.g., `send(mailbox_A, message)`, `receive(mailbox_A, message)`).

## C. Synchronization Properties of Message Passing
1. **Blocking Send**: The sending process is blocked until the message is received by the receiving process or the mailbox.
2. **Non-blocking Send**: The sending process sends the message and immediately resumes operation.
3. **Blocking Receive**: The receiver blocks until a message is available.
4. **Non-blocking Receive**: The receiver retrieves either a valid message or an empty status flag immediately.
- When both send and receive are blocking, it is known as a **Rendezvous**.

## D. Buffering Capacities
- **Zero Capacity**: The queue has maximum length 0. The sender must wait until the receiver is ready (rendezvous).
- **Bounded Capacity**: The queue has finite length $N$. If the queue is full, the sender blocks.
- **Unbounded Capacity**: The queue has infinite length. The sender never blocks.
"""

LESSONS_U2["critical-section"] = r"""# Critical Section Problem & Race Conditions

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
"""

LESSONS_U2["synchronization-hardware"] = r"""# Synchronization Hardware

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand why modern out-of-order execution processors require hardware-level atomic instructions.
- Analyze the `TestAndSet` and `CompareAndSwap` atomic instructions.
- Explain spinlocks and evaluate their suitability on uniprocessor vs multiprocessor architectures.

## B. Atomic Instructions
> **Atomic Operation**: An operation that completes in a single uninterrupted step; it cannot be interrupted or seen in an intermediate state by other processor cores.

### 1. `TestAndSet` Instruction
```c
boolean TestAndSet(boolean *target) {
    boolean rv = *target;
    *target = true;
    return rv;
}
```
Executing mutual exclusion with `TestAndSet`:
```c
do {
    while (TestAndSet(&lock))
        ; // spin-wait
    
    // Critical Section
    
    lock = false;
    
    // Remainder Section
} while (true);
```

### 2. `CompareAndSwap` Instruction (CAS)
```c
int CompareAndSwap(int *value, int expected, int new_value) {
    int temp = *value;
    if (*value == expected)
        *value = new_value;
    return temp;
}
```

## C. Spinlocks: Pros and Cons
- **Advantage**: No context-switch overhead required to put a thread to sleep and wake it up. Ideal on multicore machines if the lock is held for very short durations.
- **Disadvantage**: **Busy Waiting**. Wastes CPU clock cycles spinning in a loop while waiting. Terrible on uniprocessor machines (a spinning process starves the lock holder from getting CPU time to release the lock).
"""

LESSONS_U2["semaphores"] = r"""# Semaphores

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Define Dijkstra's Counting Semaphore and Binary Semaphore (Mutex).
- Analyze the atomic primitives: `wait()` ($P$) and `signal()` ($V$).
- Understand the non-busy-waiting semaphore implementation with process waiting queues.
- Prevent common semaphore bugs: Deadlocks and Priority Inversion.

## B. Formal Definition & Operations
> **Semaphore**: A synchronization tool comprising an integer variable $S$ that, apart from initialization, is accessed only through two standard atomic operations: `wait()` and `signal()`.

```c
// wait() - historically called P() (from Dutch 'proberen', to test)
wait(S) {
    while (S <= 0)
        ; // busy wait
    S--;
}

// signal() - historically called V() (from Dutch 'verhogen', to increment)
signal(S) {
    S++;
}
```

### Types of Semaphores
1. **Binary Semaphore (Mutex Lock)**: $S$ can only take values $0$ or $1$. Initialized to $1$ to enforce mutual exclusion.
2. **Counting Semaphore**: $S$ can range over an unrestricted integer domain, representing the number of available identical resource instances.

## C. Non-Busy Waiting Implementation
To eliminate busy waiting, semaphores are implemented with a blocked process queue:
```c
typedef struct {
    int value;
    struct process *queue;
} semaphore;

void wait(semaphore *S) {
    S->value--;
    if (S->value < 0) {
        add this process to S->queue;
        block(); // invokes kernel scheduler
    }
}

void signal(semaphore *S) {
    S->value++;
    if (S->value <= 0) {
        remove a process P from S->queue;
        wakeup(P); // places P into ready queue
    }
}
```
- **Key Invariant**: When $S \rightarrow \text{value} < 0$, its absolute magnitude $|S \rightarrow \text{value}|$ denotes the **exact count of processes currently blocked** waiting on that semaphore.

## D. Worked Example: Semaphore Counting
**Problem**: A counting semaphore $S$ is initialized to $10$. Over a period, $15$ `wait(S)` operations and $8$ `signal(S)` operations are executed.
What is the final value of $S$, and how many processes are blocked?

**Step-by-Step Solution**:
- Initial Value: $S_0 = 10$.
- Each `wait()` decrements $S$ by 1: $10 - 15 = -5$.
- Each `signal()` increments $S$ by 1: $-5 + 8 = +3$.
- Final value of semaphore $S = \mathbf{+3}$.
- Number of blocked processes = $\mathbf{0}$ (since $S > 0$, 3 resources are currently available).
"""

LESSONS_U2["classical-problems"] = r"""# Classical Synchronization Problems

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formulate and solve the Bounded-Buffer (Producer-Consumer) Problem using semaphores.
- Formulate and solve the Readers-Writers Problem, distinguishing between reader preference and writer starvation.
- Analyze the Dining Philosophers Problem and implement deadlock-free solutions.

## B. The Bounded-Buffer Problem (Producer-Consumer)
- **Shared Semaphores**:
  - `mutex = 1`: Protects buffer insertion/removal (mutual exclusion).
  - `empty = N`: Counts empty buffer slots (initialized to $N$).
  - `full = 0`: Counts filled buffer slots (initialized to $0$).

```c
// PRODUCER CODE
do {
    // produce an item in next_produced
    wait(empty);  // wait until at least 1 slot is free
    wait(mutex);  // lock buffer
    
    // add next_produced to buffer
    
    signal(mutex); // unlock buffer
    signal(full);  // signal that an item is available
} while (true);

// CONSUMER CODE
do {
    wait(full);   // wait until at least 1 item is filled
    wait(mutex);  // lock buffer
    
    // remove item from buffer into next_consumed
    
    signal(mutex); // unlock buffer
    signal(empty); // signal that a slot is free
    
    // consume next_consumed
} while (true);
```

> [!WARNING] Deadly Pitfall: Inverted Lock Order
> If a programmer accidentally writes `wait(mutex)` before `wait(empty)` in the producer code, and the buffer is full ($empty = 0$), the producer acquires the `mutex` and then blocks on `empty`. The consumer attempts to call `wait(mutex)` to consume an item, but blocks because the producer holds the mutex. **The system deadlocks!**

## C. The Dining Philosophers Problem
Five philosophers sit around a circular table with 5 bowls of rice and 5 chopsticks. A philosopher needs both adjacent chopsticks (left and right) to eat.
- If all five philosophers pick up their left chopstick simultaneously, all five are holding one chopstick and waiting for their right chopstick: **Circular Wait Deadlock!**
- **Solutions**:
  1. Allow at most 4 philosophers to sit at the table simultaneously.
  2. Require a philosopher to pick up chopsticks only if both are available (using monitors or atomic state checking).
  3. Asymmetric solution: Odd philosophers pick up left first, then right; even philosophers pick up right first, then left.
"""

LESSONS_U2["monitors"] = r"""# Monitors

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Monitors as a high-level language construct that guarantees mutual exclusion implicitly.
- Contrast semaphores with monitors.
- Analyze condition variables: `wait()` and `signal()`.
- Compare Hoare Semantics (Signal-and-Wait) with Mesa Semantics (Signal-and-Continue).

## B. Concepts & Architecture
> **Monitor**: A synchronization construct characterized by a set of programmer-defined operations provided with mutual exclusion. Only one thread can be active inside a monitor at any given time.

```mermaid
flowchart TD
    Queue["Entry Queue (Waiting to Enter Monitor)"] --> Lock["Monitor Lock"]
    Lock --> Active["Single Active Thread Executing Monitor Procedure"]
    Active --> CV["Condition Variable x.wait() Queue"]
    CV -.->|x.signal()| Active
    Active --> Exit["Exit Monitor"]
    style Active fill:#ECFDF5,stroke:#10B981
    style Lock fill:#FEE2E2,stroke:#EF4444
```

## C. Condition Variables
- `x.wait()`: The calling process is suspended until another process invokes `x.signal()`. The monitor lock is automatically released while waiting.
- `x.signal()`: Resumes exactly one suspended process on condition $x$. If no process is suspended, the signal is lost (unlike semaphores, condition variable signals do not accumulate value).
"""

LESSONS_U2["deadlock-characterization"] = r"""# Deadlock Characterization

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formally define a **Deadlock** in an operating system.
- Master the **Four Necessary Conditions for Deadlock** (Coffman's Conditions).
- Draw and evaluate Resource Allocation Graphs (RAG) with single vs multi-instance resource nodes.
- Understand why a cycle in a RAG is a necessary and sufficient condition for single-instance resources, but only a necessary condition for multi-instance resources.

## B. Formal Definitions
> **Deadlock**: A set of blocked processes each holding a resource and waiting to acquire a resource held by another process in the same set, such that no process can make progress or terminate.

## C. Coffman's Four Necessary Conditions for Deadlock
Deadlock can occur if and only if **all four** of the following conditions hold simultaneously:
1. **Mutual Exclusion**: At least one resource must be held in a non-shareable mode (only one process can use the resource at a time).
2. **Hold and Wait**: A process must currently be holding at least one resource while waiting to acquire additional resources that are held by other processes.
3. **No Preemption**: Resources cannot be forcibly preempted from a process; a resource can only be released voluntarily by the holding process after completing its task.
4. **Circular Wait**: A closed chain of processes $\{P_0, P_1, \dots, P_n\}$ exists such that $P_0$ is waiting for a resource held by $P_1$, $P_1$ is waiting for $P_2$, ..., and $P_n$ is waiting for a resource held by $P_0$.

## D. Resource Allocation Graph (RAG)
A directed bipartite graph $G = (V, E)$ where:
- $V = P \cup R$: Processes $P = \{P_1, \dots, P_n\}$ (circles) and Resources $R = \{R_1, \dots, R_m\}$ (rectangles with internal dots for instances).
- **Request Edge**: $P_i \rightarrow R_j$ (Process $P_i$ has requested an instance of $R_j$ and is currently waiting).
- **Assignment Edge**: $R_j \rightarrow P_i$ (An instance of resource $R_j$ has been allocated to process $P_i$).

```mermaid
flowchart LR
    P1((Process P1)) -->|Requests| R1[Resource R1]
    R1 -->|Allocated to| P2((Process P2))
    P2 -->|Requests| R2[Resource R2]
    R2 -->|Allocated to| P1
    style P1 fill:#FFF4ED,stroke:#EF6B3A
    style P2 fill:#FFF4ED,stroke:#EF6B3A
    style R1 fill:#EFF6FF,stroke:#2563EB
    style R2 fill:#EFF6FF,stroke:#2563EB
```

### Graph Rules & Theorems
1. **If the graph contains NO cycles**: The system is provably **deadlock-free**.
2. **If the graph contains a cycle and every resource has exactly ONE instance**: **Deadlock exists!** (Cycle is necessary and sufficient).
3. **If the graph contains a cycle but resources have MULTIPLE instances**: Deadlock **may or may not** exist (cycle is necessary, but not sufficient).
"""

LESSONS_U2["deadlock-strategies"] = r"""# Deadlock Prevention, Avoidance, Detection & Recovery

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Compare the four major strategies for handling deadlocks: Ostrich algorithm, Prevention, Avoidance, and Detection & Recovery.
- Dissect how Deadlock Prevention eliminates each of the four Coffman conditions.
- Contrast Safe States with Unsafe States.

## B. Deadlock Handling Strategies

### 1. Deadlock Prevention
Deadlock prevention ensures that at least one of the four necessary conditions cannot hold:
- **Preventing Mutual Exclusion**: Make resources shareable (e.g., read-only files). However, intrinsic devices like printers cannot be shared.
- **Preventing Hold and Wait**: Require a process to request and be allocated all its resources before beginning execution, or require it to release all held resources before requesting new ones. (Low resource utilization, starvation).
- **Preventing No Preemption**: If a process holding resources requests another resource that cannot be immediately allocated, all resources currently held are preempted and released.
- **Preventing Circular Wait**: Impose a total global ordering of all resource types $F: R \rightarrow \mathbb{N}$. Require that each process requests resources only in strictly increasing numerical order. **Provably prevents circular wait!**

### 2. Deadlock Avoidance
The OS requires advance information about the maximum resources a process will ever request during its lifetime. The system dynamically examines resource allocations to ensure that a **Circular Wait** state can never develop.

```mermaid
flowchart TD
    All["All Possible System States"] --> Safe["Safe States (Deadlock Cannot Occur)"]
    All --> Unsafe["Unsafe States (Potential Deadlock Risk)"]
    Unsafe --> Deadlock["Deadlock States"]
    style Safe fill:#ECFDF5,stroke:#10B981
    style Unsafe fill:#FFFBEB,stroke:#F59E0B
    style Deadlock fill:#FEE2E2,stroke:#EF4444
```

> [!IMPORTANT] Core Concept: Safe State vs Deadlock
> A state is **Safe** if the system can allocate resources to each process (up to its declared maximum) in some sequence without causing a deadlock. An **Unsafe State** is **NOT** a deadlock; rather, an unsafe state is one from which the OS cannot guarantee the avoidance of eventual deadlock if processes demand their worst-case declared needs.
"""

LESSONS_U2["bankers-algorithm"] = r"""# Banker's Algorithm (Deadlock Avoidance)

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Dijkstra's Banker's Algorithm for multi-instance deadlock avoidance.
- Construct and compute the **Need Matrix**: $\text{Need}[i, j] = \text{Max}[i, j] - \text{Allocation}[i, j]$.
- Execute the Safety Algorithm step by step, maintaining Work and Finish vectors.
- Implement the Resource-Request Algorithm to determine whether an immediate allocation maintains safety.
- Solve complete university numerical problems with full tabular traces.

## B. Data Structures
Let $N$ be the number of processes and $M$ be the number of resource types:
1. `Available[M]`: Vector of length $M$. If `Available[j] = k`, $k$ instances of resource type $R_j$ are free.
2. `Max[N][M]`: $N \times M$ matrix. If `Max[i][j] = k`, process $P_i$ may request at most $k$ instances of $R_j$.
3. `Allocation[N][M]`: $N \times M$ matrix. If `Allocation[i][j] = k`, $P_i$ is currently allocated $k$ instances of $R_j$.
4. `Need[N][M]`: $N \times M$ matrix representing remaining resource need:
   $$\text{Need}[i][j] = \text{Max}[i][j] - \text{Allocation}[i][j]$$

## C. The Safety Algorithm
1. Let `Work = Available` (vector of length $M$) and `Finish[i] = False` for all $i = 0, 1, \dots, N-1$.
2. Find an index $i$ such that:
   - `Finish[i] == False`
   - `Need[i] <= Work`
   If no such $i$ exists, proceed to Step 4.
3. Update:
   - `Work = Work + Allocation[i]`
   - `Finish[i] = True`
   Return to Step 2.
4. If `Finish[i] == True` for all $i$, then the system is in a **Safe State**, and the order of processes visited forms a **Safe Sequence**.

## D. Worked University Numerical Problem

Consider 5 processes ($P_0$ through $P_4$) and 3 resource types ($A, B, C$) with total system instances: $A = 10, B = 5, C = 7$.

Given the current allocation snapshot:

| Process | Allocation ($A, B, C$) | Max ($A, B, C$) | Available ($A, B, C$) |
|---|---|---|---|
| $P_0$ | $0, 1, 0$ | $7, 5, 3$ | $3, 3, 2$ |
| $P_1$ | $2, 0, 0$ | $3, 2, 2$ | |
| $P_2$ | $3, 0, 2$ | $9, 0, 2$ | |
| $P_3$ | $2, 1, 1$ | $2, 2, 2$ | |
| $P_4$ | $0, 0, 2$ | $4, 3, 3$ | |

### Step 1: Calculate the Need Matrix ($\text{Need} = \text{Max} - \text{Allocation}$)
- $\text{Need}(P_0) = (7-0, 5-1, 3-0) = \mathbf{(7, 4, 3)}$
- $\text{Need}(P_1) = (3-2, 2-0, 2-0) = \mathbf{(1, 2, 2)}$
- $\text{Need}(P_2) = (9-3, 0-0, 2-2) = \mathbf{(6, 0, 0)}$
- $\text{Need}(P_3) = (2-2, 2-1, 2-1) = \mathbf{(0, 1, 1)}$
- $\text{Need}(P_4) = (4-0, 3-0, 3-2) = \mathbf{(4, 3, 1)}$

### Step 2: Execute the Safety Algorithm
Initial Work vector: $\text{Work} = (3, 3, 2)$.

- **Iteration 1**:
  - Test $P_0$: $\text{Need}(P_0) = (7, 4, 3) \le (3, 3, 2)$? **No** ($7 > 3$).
  - Test $P_1$: $\text{Need}(P_1) = (1, 2, 2) \le (3, 3, 2)$? **YES!**
    - $P_1$ can finish.
    - New $\text{Work} = \text{Work} + \text{Allocation}(P_1) = (3, 3, 2) + (2, 0, 0) = \mathbf{(5, 3, 2)}$.
    - $\text{Finish}[P_1] = \text{True}$. Safe sequence so far: $\langle P_1 \rangle$.

- **Iteration 2**:
  - Test $P_3$: $\text{Need}(P_3) = (0, 1, 1) \le (5, 3, 2)$? **YES!**
    - $P_3$ can finish.
    - New $\text{Work} = (5, 3, 2) + (2, 1, 1) = \mathbf{(7, 4, 3)}$.
    - $\text{Finish}[P_3] = \text{True}$. Safe sequence so far: $\langle P_1, P_3 \rangle$.

- **Iteration 3**:
  - Test $P_4$: $\text{Need}(P_4) = (4, 3, 1) \le (7, 4, 3)$? **YES!**
    - $P_4$ can finish.
    - New $\text{Work} = (7, 4, 3) + (0, 0, 2) = \mathbf{(7, 4, 5)}$.
    - $\text{Finish}[P_4] = \text{True}$. Safe sequence so far: $\langle P_1, P_3, P_4 \rangle$.

- **Iteration 4**:
  - Test $P_0$: $\text{Need}(P_0) = (7, 4, 3) \le (7, 4, 5)$? **YES!**
    - $P_0$ can finish.
    - New $\text{Work} = (7, 4, 5) + (0, 1, 0) = \mathbf{(7, 5, 5)}$.
    - $\text{Finish}[P_0] = \text{True}$. Safe sequence so far: $\langle P_1, P_3, P_4, P_0 \rangle$.

- **Iteration 5**:
  - Test $P_2$: $\text{Need}(P_2) = (6, 0, 0) \le (7, 5, 5)$? **YES!**
    - $P_2$ can finish.
    - New $\text{Work} = (7, 5, 5) + (3, 0, 2) = \mathbf{(10, 5, 7)}$.
    - $\text{Finish}[P_2] = \text{True}$.

**Conclusion**: All processes finished ($\text{Finish} == \text{True}$).
The system is in a **SAFE STATE** with Safe Sequence:
$$\mathbf{\langle P_1, P_3, P_4, P_0, P_2 \rangle}$$

## E. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Put this algorithm into practice in the **[Deadlock Lab](/labs/deadlock)**. You can run Banker's safety checks, request safety tests, and cycle detection with live matrix updates.
"""

LESSONS_U2["deadlock-detection"] = r"""# Deadlock Detection & Recovery

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formulate the Wait-For Graph (WFG) variant of resource allocation graphs for single-instance resources.
- Execute the Deadlock Detection Algorithm for multi-instance resources.
- Compare deadlock recovery mechanisms: Process Termination vs Resource Preemption.

## B. Single-Instance Resources: The Wait-For Graph
If all resources have only a single instance:
1. Collapse resource nodes out of the Resource Allocation Graph.
2. Draw a directed edge $P_i \rightarrow P_j$ if $P_i$ is waiting for a resource held by $P_j$.
- **Theorem**: An operating system is in deadlock if and only if the **Wait-For Graph contains a cycle**. Cycle detection takes $\mathcal{O}(V^2)$ operations via Depth-First Search (DFS).

```mermaid
flowchart LR
    P1((P1)) --> P2((P2))
    P2 --> P3((P3))
    P3 --> P1
    style P1 fill:#FEE2E2,stroke:#EF4444
    style P2 fill:#FEE2E2,stroke:#EF4444
    style P3 fill:#FEE2E2,stroke:#EF4444
```

## C. Deadlock Recovery Mechanisms
1. **Process Termination**:
   - Abort all deadlocked processes (brute-force; expensive computation lost).
   - Abort one process at a time until the deadlock cycle is broken (requires running detection after each termination).
2. **Resource Preemption**:
   - **Selecting a Victim**: Preempt from processes with minimum cost (consumed least CPU time).
   - **Rollback**: Roll back the victim process to a safe checkpoint state.
   - **Starvation Prevention**: Ensure the same process is not repeatedly chosen as the victim (include rollback count in cost function).
"""

LESSONS_U2["address-binding"] = r"""# Address Spaces & Address Translation

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Distinguish between Logical (Virtual) Address Spaces and Physical Address Spaces.
- Trace the three stages of Address Binding: Compile Time, Load Time, and Execution Time.
- Understand the role of the Memory Management Unit (MMU) and Relocation (Base) Registers.

## B. Concepts & Architecture
> **Logical Address (Virtual Address)**: An address generated by the CPU during instruction execution.
>
> **Physical Address**: An address recognized by the hardware memory controller and loaded into the memory address register (MAR) of physical RAM.
>
> **Memory Management Unit (MMU)**: The hardware component that maps virtual addresses to physical addresses at runtime.

```mermaid
flowchart LR
    CPU["CPU generates\nLogical Address\n(e.g., 346)"] --> MMU["MMU Hardware\n(Adds Base Register 14000)"]
    MMU --> MAR["Physical Address\n(14346)"]
    MAR --> RAM["Physical RAM"]
    style MMU fill:#ECFDF5,stroke:#10B981
```

## C. The Three Stages of Address Binding
1. **Compile Time**: If it is known at compile time where the process will reside in memory, **absolute code** can be generated. If the starting location changes, the code must be recompiled. (MS-DOS `.COM` programs).
2. **Load Time**: If memory location is not known at compile time, the compiler generates **relocatable code**. Binding is delayed until load time. If the starting address changes, we only need to reload the program.
3. **Execution Time (Runtime Binding)**: If the process can be moved during its execution from one memory segment to another (e.g., swapping), binding is delayed until runtime. Requires hardware MMU support (Base and Limit registers).
"""

LESSONS_U2["swapping"] = r"""# Swapping

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Define swapping and explain its role in increasing the degree of multiprogramming.
- Calculate swap latency over secondary storage buses.
- Understand how mobile operating systems (Android, iOS) diverge from standard disk swapping.

## B. Concepts & Mechanics
> **Swapping**: A memory management technique where a temporarily idle process is moved from main memory to a backing store (Swap Space / Pagefile on disk), and later brought back into memory for continued execution.

- **Roll Out, Roll In**: Priority-based swapping where lower-priority processes are swapped out to allow higher-priority processes to load and execute.
- **Latency Formula**:
  $$\text{Swap Time} = \frac{\text{Process Memory Size}}{\text{Disk Transfer Rate}} + \text{Disk Seek Overhead}$$
  *Example*: Swapping a 500 MB process to a disk with a 100 MB/s transfer rate takes 5 seconds each way (10 seconds total context-switch delay). This is why modern operating systems swap pages (paging) rather than entire processes.
"""

LESSONS_U2["contiguous-allocation"] = r"""# Contiguous Memory Allocation

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Contiguous Memory Allocation with Fixed and Variable partitions.
- Master the dynamic storage allocation strategies: First-Fit, Best-Fit, and Worst-Fit.
- Distinguish between **Internal Fragmentation** and **External Fragmentation**.
- Analyze memory Compaction and the 50-percent rule.

## B. Dynamic Storage Allocation Strategies
When variable-sized memory holes are available:
1. **First-Fit**: Allocate the **first** hole from the beginning of memory that is large enough to satisfy the process. Fastest strategy.
2. **Best-Fit**: Search the **entire list** and allocate the **smallest** hole that is large enough. Leaves behind tiny unusable leftover holes.
3. **Worst-Fit**: Search the **entire list** and allocate the **largest** hole available. Leaves behind the largest leftover hole, which may be useful for subsequent processes.

## C. Fragmentation Definitions
> **External Fragmentation**: Total free memory space exists to satisfy a request, but the available space is broken into small non-contiguous blocks scattered across RAM.
>
> **Internal Fragmentation**: Unused memory that resides internal to a partition because memory was allocated in fixed block sizes larger than requested by the process.

## D. Worked Example: First-Fit, Best-Fit, Worst-Fit

Given memory partition holes in order: **100 KB, 500 KB, 200 KB, 300 KB, 600 KB**.
Process requests arrive in order: **212 KB, 417 KB, 112 KB, 426 KB**.

### 1. First-Fit Allocation:
- **P1 (212 KB)**: Fits in 500 KB hole. (Leftover: 288 KB).
- **P2 (417 KB)**: Fits in 600 KB hole. (Leftover: 183 KB).
- **P3 (112 KB)**: Fits in 288 KB hole. (Leftover: 176 KB).
- **P4 (426 KB)**: Must wait! Largest available hole is 300 KB. (Allocation fails!).

### 2. Best-Fit Allocation:
- **P1 (212 KB)**: Smallest sufficient hole is 300 KB. (Leftover: 88 KB).
- **P2 (417 KB)**: Smallest sufficient hole is 500 KB. (Leftover: 83 KB).
- **P3 (112 KB)**: Smallest sufficient hole is 200 KB. (Leftover: 88 KB).
- **P4 (426 KB)**: Smallest sufficient hole is 600 KB. (Leftover: 174 KB).
- **Result**: **All 4 processes are allocated successfully!**

### 3. Worst-Fit Allocation:
- **P1 (212 KB)**: Largest hole is 600 KB. (Leftover: 388 KB).
- **P2 (417 KB)**: Largest hole is 500 KB. (Leftover: 83 KB).
- **P3 (112 KB)**: Largest hole is 388 KB. (Leftover: 276 KB).
- **P4 (426 KB)**: Must wait! Largest available hole is 300 KB. (Allocation fails!).

## E. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Experiment with First-Fit, Best-Fit, and Worst-Fit dynamic partition placement in the **[Memory Allocation Lab](/labs/memory-allocation)**.
"""

LESSONS_U2["paging"] = r"""# Paging

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formulate the mechanics of Paging as a non-contiguous memory management scheme.
- Map logical addresses $(p, d)$ to physical addresses $(f, d)$ using a Page Table.
- Model the Translation Lookaside Buffer (TLB) and calculate the **Effective Access Time (EAT)**.
- Prove why paging eliminates external fragmentation while suffering from internal fragmentation.

## B. Basic Principle & Address Translation
Main memory is divided into fixed-sized blocks called **Frames**. Logical memory is divided into blocks of the same size called **Pages**.
- **Logical Address**: Generated by CPU, divided into:
  - **Page Number ($p$)**: Index into the Page Table containing the base physical frame address.
  - **Page Offset ($d$)**: Displacement within the page.

```mermaid
flowchart LR
    CPU["CPU (p, d)"] --> PT["Page Table\nIndex p -> Frame f"]
    PT --> PA["Physical Address\n(f, d)"]
    PA --> RAM["Physical RAM Frame f"]
    style PT fill:#EFF6FF,stroke:#2563EB
    style RAM fill:#ECFDF5,stroke:#10B981
```

If the logical address space is $2^m$ and page size is $2^n$ bytes:
- High-order $m - n$ bits designate page number $p$.
- Low-order $n$ bits designate page offset $d$.

## C. Translation Lookaside Buffer (TLB) & Effective Access Time (EAT)
Because the page table resides in main memory, every memory access requires **two memory accesses**: one for the page table entry, and one for the actual byte.
To accelerate translation, a high-speed associative hardware cache called the **TLB** is used.

### Effective Access Time (EAT) Formula:
Let:
- $\alpha$: TLB Hit Ratio ($0.0 \le \alpha \le 1.0$)
- $\epsilon$: TLB Search Time (typically 10–20ns)
- $m$: Main Memory Access Time (typically 100ns)

$$\text{EAT} = \alpha \times (\epsilon + m) + (1 - \alpha) \times (\epsilon + 2m)$$

### Worked Numerical Example
**Problem**: Memory access time is 100ns. TLB lookup takes 20ns. If the TLB hit ratio is 80% (0.80), compute the Effective Access Time.
$$\text{EAT} = 0.80 \times (20 + 100) + (1 - 0.80) \times (20 + 2 \times 100)$$
$$\text{EAT} = 0.80 \times 120\text{ns} + 0.20 \times 220\text{ns} = 96\text{ns} + 44\text{ns} = \mathbf{140\text{ns}}$$
If the TLB hit ratio increases to 98%:
$$\text{EAT} = 0.98 \times 120 + 0.02 \times 220 = 117.6 + 4.4 = \mathbf{122\text{ns}}$$
"""

LESSONS_U2["segmentation"] = r"""# Segmentation

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Segmentation as a memory management scheme that aligns with the programmer's view of a program.
- Map logical addresses $\langle s, d \rangle$ through a Segment Table (Base and Limit).
- Contrast Paging and Segmentation across transparency, fragmentation, and protection.

## B. Concepts & Translation
A program is a collection of logical segments: main program, procedures, functions, global variables, stack, and heap.
- **Logical Address**: $\langle \text{segment-number } s, \text{offset } d \rangle$.
- **Segment Table**:
  - **Base**: Starting physical memory address of the segment.
  - **Limit**: Exact length of the segment.

```mermaid
flowchart LR
    CPU["CPU <s, d>"] --> Check{"d < Limit?"}
    Check -- Yes --> Add["Physical Address = Base + d"]
    Check -- No --> Trap["TRAP: Addressing Error\n(Segmentation Fault)"]
    Add --> RAM["Physical Memory"]
    style Check fill:#FFFBEB,stroke:#F59E0B
    style Trap fill:#FEE2E2,stroke:#EF4444
    style RAM fill:#ECFDF5,stroke:#10B981
```

## C. Comparison: Paging vs Segmentation

| Feature | Paging | Segmentation |
|---|---|---|
| **Programmer View** | Invisible / Transparent to programmer | Reflects programmer's modular view |
| **Block Size** | Fixed size (e.g., 4 KB) | Variable size (determined by segment length) |
| **Address Structure** | Single integer divided by hardware into $p$ and $d$ | Two-dimensional address $\langle s, d \rangle$ |
| **Fragmentation** | Suffers from internal fragmentation; no external | Suffers from external fragmentation; no internal |
| **Protection & Sharing**| Difficult to protect logical units cleanly | Natural: entire code procedure or array shared |
"""

for tid, content in LESSONS_U2.items():
    out_path = os.path.join(LESSONS_DIR, f"{tid}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated Unit 2 lesson: {tid}.md ({len(content)} chars)")
