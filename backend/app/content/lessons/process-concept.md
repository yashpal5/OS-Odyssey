# Process Concept & State Transitions

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Formulate the precise distinction between a passive program on disk and an active process in memory.
- Trace the five distinct memory segments of a process in RAM: Text, Initialized Data, BSS, Heap, and Stack.
- Master the Five-State Process Model (New, Ready, Running, Waiting/Blocked, Terminated) and identify the specific OS events triggering each transition.
- Dissect the Process Control Block (PCB) and understand the mechanics and latency of a CPU Context Switch.

## B. Formal Definitions
> **Process**: A program in execution. It is the fundamental unit of work in a modern time-sharing operating system.
>
> **Process Control Block (PCB)**: A dedicated kernel data structure that stores all metadata, register contents, memory limits, and state flags required to manage an individual process.
>
> **Context Switch**: The computational procedure of saving the hardware execution context (program counter, registers, stack pointer) of a currently running process and restoring the saved context of another process so that execution can seamlessly resume.

## C. Program vs Process: Key Distinctions

| Characteristic | Program | Process |
|---|---|---|
| **Nature** | Passive entity stored as an executable binary on disk (e.g., `main.exe`, `/bin/bash`). | Active entity loaded in memory with allocated system resources and a dedicated Program Counter. |
| **Lifetime** | Permanent until explicitly deleted from storage. | Temporary; created, executed, and terminated. |
| **Resources** | Consumes only secondary storage space. | Consumes CPU time, RAM pages, file descriptors, and registers. |
| **Analogy** | A written cooking recipe in a book. | The active chef cooking the meal in the kitchen using ingredients. |

## D. Process Memory Layout in RAM

```mermaid
flowchart TD
    subgraph Memory["32-bit / 64-bit Process Virtual Memory"]
        Stack["Stack (High Memory)
• Function parameters
• Local variables
• Return addresses
(Grows Downward ↓)"]
        Hole["Free Unallocated Address Space"]
        Heap["Heap
• Dynamic memory allocated at runtime
(malloc / new)
(Grows Upward ↑)"]
        BSS["Uninitialized Data (BSS)
• Global & static variables initialized to zero"]
        Data["Initialized Data
• Global & static variables with explicit initial values"]
        Text["Text Segment (Low Memory)
• Compiled machine code instructions
(Read-Only)"]
    end
    Stack --> Hole
    Heap --> Hole
    style Stack fill:#EFF6FF,stroke:#2563EB
    style Heap fill:#ECFDF5,stroke:#10B981
    style Text fill:#FFF4ED,stroke:#EF6B3A
```

## E. Five-State Process Model & Transitions

```mermaid
stateDiagram-v2
    [*] --> New: Process Created (fork)
    New --> Ready: Admitted to memory
    Ready --> Running: Scheduler Dispatch
    Running --> Ready: Timer Interrupt / Quantum Expired
    Running --> Waiting: I/O Request or Wait Event
    Waiting --> Ready: I/O or Event Completion
    Running --> Terminated: Exit / Abort
    Terminated --> [*]
```

### State Definitions & Trigger Events
1. **New**: The process is being created (e.g., by `fork()`), but its PCB and memory structures have not yet been fully initialized.
2. **Ready**: The process has loaded into memory and has all necessary resources allocated; it is waiting in the Ready Queue exclusively for CPU time.
3. **Running**: The process's machine instructions are actively being executed on a CPU core.
4. **Waiting (Blocked)**: The process cannot execute even if the CPU were free because it is waiting for an external event (e.g., disk read completion, network packet, or semaphore signal).
5. **Terminated**: The process has completed execution (via `exit()`); its resources are released, but its exit status remains in the process table until collected by its parent process (preventing zombie processes).

## F. The Process Control Block (PCB)
The operating system represents each process using a PCB (in Linux, `struct task_struct` defined in `<linux/sched.h>`):
- **Process ID (PID)**: Unique integer identifying the process.
- **Process State**: Current state (Ready, Running, Blocked, etc.).
- **Program Counter (PC)**: Address of the next machine instruction to execute.
- **CPU Registers**: Accumulators, index registers, stack pointers (`RSP`), base pointers (`RBP`), and condition flags.
- **CPU Scheduling Information**: Priority level, scheduling queue pointers, remaining time quantum.
- **Memory-Management Information**: Base and limit registers, or page table directory pointers (`CR3`).
- **Accounting Information**: CPU time consumed, clock ticks, account numbers.
- **I/O Status Information**: List of allocated devices, open file descriptor table.

## G. Mechanics of a Context Switch
When an interrupt occurs (e.g., timer quantum expiration):
1. The CPU hardware traps into the kernel, saving the program counter and status flags onto the kernel stack.
2. The OS kernel saves the remaining CPU registers of Process $P_0$ into its PCB ($PCB_0$).
3. The scheduler selects Process $P_1$ from the ready queue.
4. The OS loads the memory context (switches page table register `CR3`) and loads $P_1$'s register values from $PCB_1$.
5. The CPU executes `iret` / `sysret`, resuming $P_1$ at its saved program counter.
- **Context Switch Overhead**: Context switching is pure overhead; the CPU performs zero useful user computation while switching registers and flushing cache/TLB entries. Typically takes 1 to 10 microseconds.

## H. University Exam Preparation
- **Question**: *Draw and explain the 5-state process transition diagram. Under what conditions does a process move from Running to Ready vs Running to Waiting?* [8 Marks]
  - **Key Distinction**: Running $ightarrow$ Ready is caused by **involuntary preemption** (timer tick or higher-priority arrival). Running $ightarrow$ Waiting is caused by **voluntary blocking** (process explicitly requests I/O or sleep).
