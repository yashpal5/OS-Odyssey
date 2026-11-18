"""Generate deep theoretical lessons for Unit 1 based on professor's notes.
Topics:
1. os-types
2. os-structure
3. system-calls
4. system-programs
5. virtual-machines
6. process-concept
7. threads
8. cooperating-processes
9. cpu-scheduling
10. multiprocessor-scheduling
11. real-time-scheduling
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LESSONS_DIR = os.path.join(BASE_DIR, "backend", "app", "content", "lessons")
os.makedirs(LESSONS_DIR, exist_ok=True)

LESSONS_U1 = {}

LESSONS_U1["os-types"] = """# Types of Operating Systems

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
   - $\text{CPU Utilization} = \frac{110ms}{290ms} \times 100\% = \mathbf{37.93\%}$.

2. **Multiprogrammed Execution**:
   - Time 0ms to 50ms: Job A executes on CPU (Job A CPU finished, starts 100ms I/O until t=150ms).
   - Time 50ms to 110ms: Job B immediately executes on CPU (Job B CPU finished, starts 80ms I/O until t=190ms).
   - Time 110ms to 150ms: Both jobs are performing I/O. CPU is idle.
   - Time 150ms: Job A I/O finishes.
   - Time 190ms: Job B I/O finishes.
   - Total Elapsed Time = $190ms$.
   - Total CPU Busy Time = $110ms$.
   - $\text{CPU Utilization} = \frac{110ms}{190ms} \times 100\% = \mathbf{57.89\%}$.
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
- **CPU Utilization Formula**: $U = \frac{\sum \text{Burst Times}}{\text{Makespan}} \times 100\%$
- **Degree of Multiprogramming**: The number of processes currently maintained in physical memory.
- **Key Takeaways**: Batch systems maximize sequential throughput; multiprogramming overlaps CPU and I/O; time-sharing guarantees interactive multi-user access; RTOS guarantees deterministic response deadlines.
"""

LESSONS_U1["os-structure"] = """# OS Structure & Services

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Identify the core services provided by an operating system to users, programs, and hardware.
- Understand the dual-mode operation of modern hardware (User Mode vs Kernel Mode) and privilege levels.
- Evaluate the architectural paradigms of operating systems: Monolithic, Layered, Microkernel, and Modular kernels.
- Analyze the trade-offs between performance, reliability, extensibility, and maintainability across kernel designs.

## B. Introduction
An operating system is among the largest and most complex software systems ever constructed. To manage this complexity, operating systems are architected into hierarchical layers and distinct components. The structure dictates how services—such as process creation, file manipulation, device control, and network communication—are delivered to user applications while maintaining system stability and security against accidental or malicious corruption.

## C. Formal Definition
> **Dual-Mode Operation**: A hardware-supported mechanism that provides at least two separate modes of execution: **User Mode** (mode bit = 1) with restricted instruction set privileges, and **Kernel Mode** (mode bit = 0, also called Supervisor or Privileged Mode) with full direct access to all hardware and memory.
>
> **Monolithic Kernel**: An OS architecture where all core operating system services (scheduler, virtual memory, device drivers, network stack, and file system) run in a single large address space in kernel mode.
>
> **Microkernel**: A minimalist OS architecture that strips the kernel down to essential primitives (address space management, inter-process communication, and basic scheduling), moving all other services (file systems, device drivers) into user-space servers.

## D. Explanation in Simple Language
Think of an operating system like a secure bank:
1. **User Mode**: Customers in the lobby. Customers can fill out deposit slips and talk to tellers, but they are strictly barred from entering the cash vault or altering account ledgers directly.
2. **Kernel Mode**: Bank officers inside the secure vault. They have keys to the vault and can authorize cash transfers and update records.
3. **Monolithic Architecture**: The bank manager, tellers, security guards, cleaning staff, and loan officers all sit inside the same room with the vault keys. If any single employee faints or behaves recklessly, the entire bank crashes.
4. **Microkernel Architecture**: Only the security guard sits in the vault. All tellers and loan officers sit in separate offices outside. When a teller needs money from the vault, they send an official message through the security guard.

## E. Detailed Working & Mechanics

### 1. Operating System Services
Operating system services are divided into two main categories:
1. **User Services**:
   - **User Interface (UI)**: Command-Line Interface (CLI), Graphical User Interface (GUI), or Batch interfaces.
   - **Program Execution**: Ability to load programs into memory, allocate resources, and run them to termination.
   - **I/O Operations**: Uniform device interfaces hiding hardware register complexity.
   - **File-System Manipulation**: Reading, writing, creating, deleting, and searching directory structures.
   - **Communications**: Inter-Process Communication (IPC) via shared memory or message passing.
   - **Error Detection**: Handling CPU exceptions, memory parity errors, arithmetic overflow, and device timeouts.
2. **System Efficient Operation Services**:
   - **Resource Allocation**: Distributing CPU cycles, main memory, and peripheral devices among multiple concurrent processes.
   - **Accounting**: Tracking computational usage for system administrators and billing.
   - **Protection and Security**: Enforcing access controls so concurrent processes cannot corrupt one another.

### 2. Kernel Architectural Paradigms

#### A. Monolithic Kernels (Linux, early UNIX, MS-DOS)
- Every subsystem (VFS, IPC, TCP/IP, Scheduler, Device Drivers) compiles into a single executable binary executing in Ring 0.
- **Communication**: Subsystems communicate directly through fast C function calls.
- **Risk**: A bug in a third-party graphics card driver can execute an invalid memory write that corrupts kernel page tables, causing a kernel panic (Blue Screen of Death).

#### B. Layered Architecture (THE System)
- System is divided into $N$ layers ($L_0$ to $L_N$), where Layer 0 is hardware and Layer $N$ is user interface.
- Layer $M$ can only invoke routines provided by Layer $M-1$.
- **Benefit**: Modularity and simplified debugging.
- **Drawback**: Performance degradation due to parameter passing through multiple overhead layers.

#### C. Microkernel Architecture (Mach, QNX, Minix)
- The kernel provides only: Low-level memory virtualization, Thread scheduling, and IPC (message passing).
- Drivers, File Systems, and Network stacks run as user-space server processes.
- **Benefit**: Fault isolation. If the file system server crashes, it can be restarted without crashing the operating system.
- **Drawback**: Performance penalty due to frequent context switching between user mode and kernel mode for IPC message passing.

#### D. Modular / Loadable Kernel Modules (LKM - Modern Linux)
- A hybrid approach. The core kernel is monolithic, but device drivers, network protocols, and file system formats can be dynamically loaded and unloaded into kernel memory at runtime without rebooting.

## F. Architecture & Visual Diagrams

```mermaid
flowchart TD
    subgraph Monolithic["Monolithic Kernel (Linux)"]
        UserM1["User Apps"] -->|System Call| KernelSpace1["Kernel Mode (Single Address Space)\n• Scheduler\n• Virtual Memory\n• File Systems\n• Network Stack\n• Device Drivers"]
        KernelSpace1 --> HW1["Hardware"]
        style KernelSpace1 fill:#FEE2E2,stroke:#EF4444
    end

    subgraph Microkernel["Microkernel Architecture (QNX / Mach)"]
        UserM2["User Apps"] <-->|IPC| FS["File Server (User)"]
        UserM2 <-->|IPC| Net["Net Driver (User)"]
        FS <-->|IPC| MK["Microkernel (Ring 0)\n• IPC\n• Basic Scheduling\n• Low-level Memory"]
        Net <-->|IPC| MK
        MK --> HW2["Hardware"]
        style MK fill:#D1FAE5,stroke:#10B981
        style FS fill:#EFF6FF,stroke:#2563EB
        style Net fill:#EFF6FF,stroke:#2563EB
    end
```

## G. Real-Life Example
- **Monolithic**: A passenger jet where the cockpit, passenger cabin, and engine controls share an open floor plan. Fast communication, but any fire quickly spreads everywhere.
- **Microkernel**: Spacecraft architecture (e.g., QNX in space rovers). The core flight controller is minimal; if the camera telemetry service crashes, the core navigation controller isolates the error, reboots the camera daemon, and continues mission-critical flight operations.

## H. Technical Example
In Linux, running `lsmod` displays currently loaded Loadable Kernel Modules (e.g., `ext4`, `nvidia`, `usbcore`). Running `modprobe` dynamically inserts or removes these modules directly into the running kernel address space without requiring system recompilation or rebooting.

## I. Comparison Table: Monolithic vs Microkernel

| Attribute | Monolithic Kernel | Microkernel |
|---|---|---|
| **Size of Kernel Code** | Very large (millions of lines of code) | Extremely compact (typically <50,000 lines) |
| **Execution Privilege** | All services run in Ring 0 (Kernel Mode) | Only core primitives run in Ring 0; rest in Ring 3 |
| **Performance** | High (direct function calls) | Lower (overhead of message passing and context switches) |
| **Reliability & Security** | Lower (single driver bug can panic kernel) | Higher (crashed server does not take down the OS) |
| **Extensibility** | Harder (requires module compilation) | Simple (add or restart user-space server processes) |
| **Examples** | Linux, FreeBSD, Windows NT (Hybrid Monolithic) | Mach, QNX, Minix, seL4 |

## J. University Exam Preparation

### Important Exam Points
- Why is hardware dual-mode required for OS protection? (Without it, any user program could disable interrupts or modify the OS kernel code in RAM).
- Understand the exact role of the hardware **Mode Bit** (0 = Kernel Mode, 1 = User Mode).
- Privileged instructions: Examples include `HLT` (halt CPU), modifying control registers (CR0, CR3), and instructions altering the interrupt vector table.

### Frequently Asked University Questions
1. *Explain the architectural differences between Monolithic and Microkernel operating systems. Highlight their advantages and disadvantages.* [8 Marks]
2. *Describe the dual-mode operation in modern operating systems. How does the CPU transition between User Mode and Kernel Mode?* [6 Marks]
3. *List and explain any five major services provided by an operating system.* [5 Marks]

### Common Student Mistakes
- Assuming that Windows or Linux are pure microkernels: Modern Windows and Linux are monolithic (or hybrid-monolithic) because device drivers and graphics subsystems execute in kernel space for maximum performance.
- Forgetting that system calls trigger a hardware trap that flips the mode bit from 1 to 0.

## K. Quick Revision
- **Kernel Mode**: Privileged instructions allowed, mode bit = 0, direct hardware access.
- **User Mode**: Restricted instructions, mode bit = 1, protected virtual memory.
- **Transition Mechanism**: Software interrupt, trap, or dedicated `syscall` / `sysenter` CPU instructions.
"""

LESSONS_U1["system-calls"] = """# System Calls

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Define what a system call is and explain why direct user-space hardware access is prohibited.
- Trace the exact mechanical sequence of events during a system call (User Mode $\\rightarrow$ Kernel Mode $\\rightarrow$ User Mode).
- Compare the three primary methods for passing parameters from user space to the OS kernel.
- Categorize system calls across Process Control, File Management, Device Management, Information Maintenance, and Communications.

## B. Introduction
User programs must perform input/output operations, allocate dynamic memory, and communicate across networks. However, allowing arbitrary user code to write directly to physical hard drives or network cards would destroy system security and data integrity. The **System Call Interface** serves as the authorized gateway, providing a controlled, API-level mechanism for user applications to request privileged kernel services.

## C. Formal Definition
> **System Call**: The programmatic interface through which a running application requests a service directly from the operating system kernel.
>
> **Trap / Software Interrupt**: A CPU mechanism initiated by software instruction that switches the CPU from user mode to kernel mode and transfers control to a pre-defined handler located in the kernel's Interrupt Vector Table (IVT).
>
> **Application Programming Interface (API)**: A set of standardized high-level library functions (such as POSIX API in UNIX/Linux or Win32 API in Windows) that wrap low-level system call instructions for application programmers.

## D. Explanation in Simple Language
Imagine you want to withdraw cash from a high-security bank vault:
1. You (User Application) are not permitted to walk into the vault and grab cash yourself.
2. Instead, you walk up to the teller window (API function, e.g., `read()` or `write()`).
3. You slide a withdrawal slip (system call parameters) under the bulletproof glass.
4. The teller passes your request through a secure drawer into the vault (Hardware Trap / Mode Switch).
5. The vault guard verifies your ID, checks your account ledger, and retrieves the cash (Kernel System Call Handler).
6. The cash and status receipt are handed back to you through the drawer, and you resume your shopping (Return to User Mode).

## E. Detailed Working: Step-by-Step System Call Traversal

```mermaid
sequenceDiagram
    autonumber
    actor User as User Application
    participant Lib as C Library (glibc API)
    participant Trap as Hardware Trap Interface
    participant Kernel as Kernel System Call Table
    participant Driver as Hardware Device Driver

    User->>Lib: Call printf("Hello World")
    Note over Lib: Formats string, calls write(1, buf, len)
    Lib->>Trap: Load syscall #1 (sys_write) into RAX, execute syscall instruction
    Note over Trap: Mode Bit changes 1 -> 0 (User -> Kernel)
    Trap->>Kernel: Jump to system_call handler via IVT
    Kernel->>Kernel: Look up entry in sys_call_table[RAX]
    Kernel->>Driver: Invoke tty_write() device handler
    Driver-->>Kernel: Return bytes written count
    Kernel->>Trap: Place return value into RAX register
    Note over Trap: Mode Bit changes 0 -> 1 (Kernel -> User)
    Trap-->>Lib: sysret / iret instruction
    Lib-->>User: Control returns to application
```

### Parameter Passing Mechanisms
When invoking a system call, the application must pass parameters (e.g., file descriptor, buffer pointer, byte length). Three main methods exist:
1. **CPU Registers**: Parameters are loaded directly into hardware registers (e.g., `RDI`, `RSI`, `RDX` in x86-64).
   - *Advantage*: Fastest method.
   - *Disadvantage*: Limited by the physical number of CPU registers.
2. **Block / Table in Memory**: Parameters are written into a contiguous memory block, and a pointer to the block's address is passed in a single register.
   - *Advantage*: Accommodates arbitrarily large or complex parameter lists.
   - *Used by*: Linux and Solaris when parameters exceed register limits.
3. **Stack**: Parameters are pushed onto the program call stack by the application and popped off by the operating system kernel.

## F. Categories of System Calls

| Category | Typical POSIX/Linux Calls | Typical Windows Calls | Purpose |
|---|---|---|---|
| **Process Control** | `fork()`, `execve()`, `exit()`, `wait()` | `CreateProcess()`, `ExitProcess()`, `WaitForSingleObject()` | Process creation, termination, loading, and synchronization. |
| **File Management** | `open()`, `read()`, `write()`, `close()`, `unlink()` | `CreateFile()`, `ReadFile()`, `WriteFile()`, `CloseHandle()` | Creating, reading, updating, and removing files and directories. |
| **Device Management** | `ioctl()`, `read()`, `write()` | `SetConsoleMode()`, `DeviceIoControl()` | Requesting exclusive device access, reading/writing controller buffers. |
| **Information Maintenance** | `getpid()`, `time()`, `alarm()` | `GetCurrentProcessId()`, `GetSystemTime()` | Retrieving system timestamps, process metadata, and resource statistics. |
| **Communications** | `pipe()`, `shmget()`, `socket()`, `connect()` | `CreatePipe()`, `CreateFileMapping()`, `MapViewOfFile()` | Inter-process message passing, network sockets, shared memory buffers. |
| **Protection** | `chmod()`, `chown()`, `umask()` | `SetSecurityInfo()`, `GetSecurityInfo()` | Managing file permissions and access control lists. |

## G. Real-Life Example
- When you use a video player like VLC to open a movie on a USB stick:
  1. VLC calls `open("/media/usb/movie.mp4", O_RDONLY)`.
  2. The kernel verifies the USB filesystem and allocates an open file descriptor.
  3. VLC repeatedly calls `read(fd, buffer, 4096)` to stream encoded video packets into RAM.

## H. Technical Example (x86-64 Assembly System Call)
Writing the character sequence `"OS\n"` directly to stdout without using the C library:
```nasm
section .data
    msg db 'OS', 0x0A      ; 'OS' followed by newline
    len equ $ - msg

section .text
    global _start

_start:
    ; sys_write(int fd, const char *buf, size_t count)
    mov rax, 1             ; System call number for sys_write on Linux x86-64
    mov rdi, 1             ; File descriptor 1 = stdout
    mov rsi, msg           ; Pointer to buffer in memory
    mov rdx, len           ; Length of string in bytes
    syscall                ; Hardware trap to enter kernel mode

    ; sys_exit(int error_code)
    mov rax, 60            ; System call number for sys_exit
    xor rdi, rdi           ; Exit code 0
    syscall                ; Invoke exit
```

## I. University Exam Preparation

### Frequently Asked University Questions
1. *What is a system call? Explain the sequence of steps taken by hardware and OS when a system call is made.* [7 Marks]
2. *Describe the three methods used to pass parameters from a user process to the operating system kernel.* [5 Marks]
3. *Distinguish between a user-level library function (like `printf`) and a kernel system call (like `write`).* [4 Marks]

### Common Student Mistakes
- Confusing a library call with a system call: `printf()` is a C library function that formats text in user space; it only invokes the `write()` system call when its user-space buffer flushes.
- Believing system calls are slow because of disk access: Even if no disk I/O occurs (e.g., `getpid()`), a system call incurs CPU pipeline flushes, register saving, and privilege ring switching overhead.

## J. Quick Revision
- **Mode Switch**: Hardware switches mode bit $1 \rightarrow 0$ on `syscall` and $0 \rightarrow 1$ on `sysret`.
- **System Call Table**: An array of kernel function pointers indexed by system call number stored in the `RAX`/`EAX` register.
"""

LESSONS_U1["system-programs"] = """# System Programs

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Differentiate between application programs, system programs, and the operating system kernel.
- Categorize system programs into file management, status information, programming language support, and background services.
- Understand the role of daemons and system services in modern operating systems.

## B. Introduction & Definition
> **System Programs**: A collection of utility software provided with an operating system that serves as a convenient interface between user applications and low-level system calls.

While the kernel is the core code residing permanently in memory, the majority of the user's view of an operating system is defined by its system programs (e.g., shells, compilers, file copy utilities, and background daemons).

## C. System Program Categories
1. **File Manipulation**: Programs to create, delete, copy, rename, print, and list files and directories (`ls`, `cp`, `mv`, `rm`, `cat`).
2. **Status Information**: Tools that report system metrics such as date, time, available memory, disk usage, and process status (`date`, `ps`, `top`, `df`, `free`).
3. **File Modification**: Text editors and stream modifiers used to alter file contents (`nano`, `vim`, `sed`, `grep`).
4. **Programming Language Support**: Compilers, assemblers, linkers, debuggers, and interpreters (`gcc`, `gdb`, `python`, `as`).
5. **Program Loading & Execution**: Loaders, dynamic linkers, and shell environments that load binary executables into RAM.
6. **Communications**: Tools for establishing network connections, sending messages, and transferring files (`ssh`, `scp`, `ping`, `curl`).
7. **Background Services (Daemons)**: Systems programs launched at boot time that run continuously in the background to handle tasks such as network time synchronization (`chronyd`), printer queues (`cupsd`), and task scheduling (`cron`).

```mermaid
flowchart TD
    User["User / Developer"] --> App["Application Programs (Web Browser, Games)"]
    User --> SysProg["System Programs (Shell, Compiler, File Utilities)"]
    App --> API["API / System Call Interface"]
    SysProg --> API
    API --> Kernel["OS Kernel (Ring 0)"]
    Kernel --> HW["Hardware"]
    style SysProg fill:#EFF6FF,stroke:#2563EB
    style Kernel fill:#FEE2E2,stroke:#EF4444
```

## D. Exam Preparation
- **Question**: *What are system programs? How do they differ from system calls?*
  - **Answer**: System calls are the low-level functions inside the kernel invoked via hardware traps; system programs are user-level utility executables (`/bin/ls`, `/usr/bin/gcc`) that invoke one or more system calls to accomplish practical tasks for users.
"""

LESSONS_U1["virtual-machines"] = """# Virtual Machines

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Define virtualization and explain how virtual machines abstract hardware resources.
- Compare Type 1 (Bare-Metal) and Type 2 (Hosted) Hypervisors.
- Understand CPU virtualization techniques: Trap-and-Emulate, Binary Translation, and Hardware-Assisted Virtualization (Intel VT-x / AMD-V).
- Contrast Virtual Machines with OS-level Containers (Docker).

## B. Core Concepts & Definitions
> **Virtual Machine (VM)**: A software emulation of a complete physical computer system that executes an entire guest operating system independently on simulated hardware.
>
> **Hypervisor (Virtual Machine Monitor / VMM)**: The software layer that creates, runs, and multiplexes physical hardware among multiple guest virtual machines.

### Hypervisor Architectures
1. **Type 1 Hypervisor (Bare-Metal)**:
   - Runs directly on the underlying server hardware with no intermediate host operating system.
   - High performance, minimal latency, used in enterprise data centers.
   - *Examples*: VMware ESXi, Microsoft Hyper-V, KVM, Xen.
2. **Type 2 Hypervisor (Hosted)**:
   - Runs as an application on top of an existing host operating system.
   - Easier setup for desktop users; slight performance overhead because hardware calls pass through the host OS.
   - *Examples*: Oracle VirtualBox, VMware Workstation.

```mermaid
flowchart TD
    subgraph Type1["Type 1: Bare-Metal Hypervisor"]
        VM1A["Guest OS (Linux)"] --> Hyp1["Hypervisor (ESXi / KVM)"]
        VM1B["Guest OS (Windows)"] --> Hyp1
        Hyp1 --> HW1["Server Hardware"]
        style Hyp1 fill:#ECFDF5,stroke:#10B981
    end

    subgraph Type2["Type 2: Hosted Hypervisor"]
        VM2A["Guest OS (Linux)"] --> Hyp2["Hypervisor App (VirtualBox)"]
        Hyp2 --> HostOS["Host OS (Windows / macOS)"]
        HostOS --> HW2["PC Hardware"]
        style Hyp2 fill:#EFF6FF,stroke:#2563EB
        style HostOS fill:#FFFBEB,stroke:#F59E0B
    end
```

## C. Containers vs Virtual Machines

| Feature | Virtual Machine (VM) | Container (e.g., Docker) |
|---|---|---|
| **Virtualization Level** | Full Hardware Abstraction | Operating System Kernel Abstraction |
| **Guest OS** | Each VM runs its own full guest OS kernel | Containers share the single host OS kernel |
| **Startup Time** | Minutes (boots complete OS) | Milliseconds to seconds (launches isolated process) |
| **Storage / Memory** | Gigabytes per VM | Megabytes per container |
| **Isolation** | Strong hardware isolation via hypervisor | Process isolation via kernel namespaces & cgroups |

## D. Exam Preparation
- **Key Concept**: *Trap-and-Emulate*. When a guest OS executes a privileged instruction (like disabling interrupts), the physical CPU triggers a hardware trap into the hypervisor, which emulates the effect for that guest without modifying real host hardware.
"""

LESSONS_U1["process-concept"] = """# Process Concept & State Transitions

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
        Stack["Stack (High Memory)\n• Function parameters\n• Local variables\n• Return addresses\n(Grows Downward ↓)"]
        Hole["Free Unallocated Address Space"]
        Heap["Heap\n• Dynamic memory allocated at runtime\n(malloc / new)\n(Grows Upward ↑)"]
        BSS["Uninitialized Data (BSS)\n• Global & static variables initialized to zero"]
        Data["Initialized Data\n• Global & static variables with explicit initial values"]
        Text["Text Segment (Low Memory)\n• Compiled machine code instructions\n(Read-Only)"]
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
  - **Key Distinction**: Running $\rightarrow$ Ready is caused by **involuntary preemption** (timer tick or higher-priority arrival). Running $\rightarrow$ Waiting is caused by **voluntary blocking** (process explicitly requests I/O or sleep).
"""

LESSONS_U1["threads"] = """# Threads & Concurrency

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Define a thread as the basic unit of CPU utilization.
- Contrast heavyweight processes with lightweight threads.
- Identify which resources are shared across peer threads and which are private to each thread.
- Analyze the four key benefits of multithreading: Responsiveness, Resource Sharing, Economy, and Scalability.

## B. Formal Definition & Concepts
> **Thread**: A basic unit of CPU utilization, comprising a Thread ID (TID), a Program Counter, a register set, and a private call stack.
>
> **Multithreaded Process**: A process containing multiple concurrent threads of execution that share the same code section, data section, heap, and operating system resources (such as open files and signals).

## C. Shared vs Private Thread Resources

```mermaid
flowchart TD
    subgraph Process["Single Process Address Space"]
        subgraph Shared["SHARED Among All Threads in Process"]
            Code["Code / Text Segment"]
            Data["Global & Static Data"]
            Heap["Dynamic Heap Memory"]
            Files["Open File Descriptors & Sockets"]
        end

        subgraph Private["PRIVATE to Each Individual Thread"]
            subgraph T1["Thread 1"]
                PC1["Program Counter 1"]
                R1["Registers 1"]
                S1["Private Stack 1"]
            end
            subgraph T2["Thread 2"]
                PC2["Program Counter 2"]
                R2["Registers 2"]
                S2["Private Stack 2"]
            end
        end
    end
    Shared --- Private
    style Shared fill:#EFF6FF,stroke:#2563EB
    style T1 fill:#ECFDF5,stroke:#10B981
    style T2 fill:#FFF4ED,stroke:#EF6B3A
```

## D. Process vs Thread Comparison

| Attribute | Process (Heavyweight) | Thread (Lightweight) |
|---|---|---|
| **Definition** | An independent executing program in memory. | A single execution path within a process. |
| **Address Space** | Isolated; each process has its own private virtual address space. | Shared; peer threads share the process virtual address space. |
| **Creation Overhead** | High (allocates page tables, file tables, PCB). | Low (allocates only a stack and thread control block). |
| **Context Switch Time** | Slow (requires flushing CPU cache and TLB page directories). | Fast (same page tables; only registers and stack pointer switch). |
| **Communication** | Requires explicit IPC (pipes, message queues, sockets). | Direct access to shared global variables and heap objects. |
| **Crash Impact** | If one process crashes, other processes remain unaffected. | If one thread executes an invalid pointer write (segfault), the entire process terminates. |

## E. The Four Benefits of Multithreading
1. **Responsiveness**: In interactive applications, a background thread can perform slow network requests or file downloads while the UI thread continues responding to button clicks.
2. **Resource Sharing**: Threads share memory by default, avoiding the overhead of configuring shared-memory IPC segments.
3. **Economy**: Allocating memory and resources for process creation (`fork()`) is 10 to 30 times more expensive than creating a thread (`pthread_create()`).
4. **Scalability / Multiprocessor Utilization**: On a 16-core CPU, a single-threaded process can only utilize 1 core (6.25% CPU capacity). A 16-thread process can execute across all 16 cores in parallel.

## F. Exam Preparation
- **Key Exam Point**: Understand why threads must have **private stacks**: Each thread executes independent function calls with private local variables and activation records.
"""

LESSONS_U1["cooperating-processes"] = """# Cooperating Processes & Inter-Process Communication

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Differentiate between independent and cooperating processes.
- Identify the four primary reasons for enabling process cooperation.
- Formulate the Producer-Consumer problem using a shared buffer.
- Compare Shared Memory versus Message Passing models for Inter-Process Communication (IPC).

## B. Concepts & Formal Definitions
> **Independent Process**: A process that cannot affect or be affected by the execution of another process (shares no data).
>
> **Cooperating Process**: A process that can affect or be affected by other concurrent processes (shares data or state).
>
> **Producer-Consumer Problem**: A classic paradigm for cooperating processes where a producer process generates data items placed into a buffer, and a consumer process removes and consumes them asynchronously.

### Reasons for Process Cooperation
1. **Information Sharing**: Multiple users or applications accessing a shared database or file.
2. **Computation Speedup**: Dividing a large computation (e.g., matrix multiplication) into sub-tasks running in parallel on multicore hardware.
3. **Modularity**: Organizing system functions into cooperating micro-services or pipelined CLI processes (e.g., `cat access.log | grep 404 | wc -l`).
4. **Convenience**: Allowing users to edit, compile, and run code concurrently.

## C. Models of IPC: Shared Memory vs Message Passing

```mermaid
flowchart TD
    subgraph SharedMem["Shared Memory Model"]
        P1["Process A"] <-->|Direct Read/Write| Shm["Shared Memory Region in RAM"]
        P2["Process B"] <-->|Direct Read/Write| Shm
        style Shm fill:#ECFDF5,stroke:#10B981
    end

    subgraph MsgPassing["Message Passing Model"]
        P3["Process A"] -->|send(msg)| Kernel["Kernel Mailbox / Queue"]
        Kernel -->|recv(msg)| P4["Process B"]
        style Kernel fill:#FEE2E2,stroke:#EF4444
    end
```

| Feature | Shared Memory | Message Passing |
|---|---|---|
| **Mechanism** | Region of physical RAM mapped into the address spaces of both processes. | Messages sent and received via system calls (`msgsnd`, `msgrcv`, sockets). |
| **Kernel Involvement** | Only during initial setup; subsequent reads/writes occur at memory bus speed without kernel intervention. | Kernel is invoked for every single message transfer (system call overhead). |
| **Speed** | Maximum speed (hardware memory access). | Slower due to context switches and buffer copying. |
| **Synchronization** | Responsibility of application programmers (requires semaphores/mutexes). | Handled implicitly by the kernel message queue buffers. |
| **Distributed Systems** | Difficult across networks (requires Distributed Shared Memory). | Natural and robust across computer networks (network sockets). |

## D. The Bounded Buffer Problem (Producer-Consumer)
A shared circular array `buffer[BUFFER_SIZE]` with indices `in` and `out`:
- `in`: Points to the next free slot for the producer.
- `out`: Points to the next full slot for the consumer.
- Count condition: Buffer is empty when `in == out`. Buffer is full when `(in + 1) % BUFFER_SIZE == out`.
- Without synchronization, concurrent modification of a shared `count` variable leads to race conditions (addressed in Unit 2).
"""

LESSONS_U1["cpu-scheduling"] = """# CPU Scheduling Algorithms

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
   $$RT = \text{First CPU Allocation Time} - AT$$
4. **Average Waiting Time ($\bar{W}$)**: $\bar{W} = \frac{\sum_{i=1}^N WT_i}{N}$
5. **Average Turnaround Time ($\bar{T}$)**: $\bar{T} = \frac{\sum_{i=1}^N TAT_i}{N}$
6. **CPU Utilization**: Percentage of time the CPU is actively performing useful computation:
   $$U = \frac{\sum BT_i}{\text{Makespan}} \times 100\%$$
7. **Throughput**: Number of processes completed per unit time: $\Theta = \frac{N}{\text{Makespan}}$

## D. Overview of Key Scheduling Algorithms

### 1. First-Come, First-Served (FCFS)
- **Policy**: Non-preemptive. The process that requests the CPU first is allocated the CPU first (FIFO queue).
- **Major Pitfall**: **Convoy Effect**. If a heavy CPU-bound process with a huge burst time arrives first, all short I/O-bound processes are forced to wait behind it, resulting in poor CPU and device utilization and high average waiting times.

### 2. Shortest Job First (SJF)
- **Policy**: Associates each process with the length of its next CPU burst. The process with the smallest CPU burst is allocated the CPU.
- **Optimality**: Provably optimal for minimizing average waiting time among non-preemptive algorithms.
- **Challenge**: Difficult to implement in general-purpose operating systems because the exact future CPU burst length cannot be known in advance (estimated using exponential smoothing: $\tau_{n+1} = \alpha t_n + (1-\alpha)\tau_n$).

### 3. Shortest Remaining Time First (SRTF)
- **Policy**: Preemptive version of SJF. When a new process arrives with a remaining CPU burst shorter than the currently running process's remaining burst, the running process is preempted.

### 4. Priority Scheduling
- **Policy**: A priority number is assigned to each process. The CPU is allocated to the process with the highest priority (conventions vary: in UNIX, lower number = higher priority).
- **Major Pitfall**: **Starvation (Indefinite Blocking)**. Low-priority processes may wait forever if a steady stream of higher-priority processes enters the system.
- **Solution**: **Aging**. Gradually increasing the priority of processes that wait in the system for long periods.

### 5. Round Robin (RR)
- **Policy**: Preemptive scheduling designed for time-sharing. The ready queue is treated as a circular FIFO queue. Each process is allocated the CPU for a small time slice called a **Time Quantum** ($q$).
- If $q \rightarrow \infty$, Round Robin degenerates into FCFS.
- If $q \rightarrow 0$, context switch overhead dominates and the machine thrashes. A rule of thumb is that 80% of CPU bursts should be shorter than the time quantum.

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
Processes execute strictly in arrival order: $P_1 \rightarrow P_2 \rightarrow P_3 \rightarrow P_4 \rightarrow P_5$.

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
- **Average Turnaround Time ($\bar{T}$)**: $\frac{34}{5} = \mathbf{6.80}$
- **Total Waiting Time**: $0 + 3 + 5 + 5 + 6 = 19$
- **Average Waiting Time ($\bar{W}$)**: $\frac{19}{5} = \mathbf{3.80}$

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
- **Average Turnaround Time ($\bar{T}$)**: $\frac{30}{5} = \mathbf{6.00}$
- **Total Waiting Time**: $1 + 6 + 0 + 2 + 6 = 15$
- **Average Waiting Time ($\bar{W}$)**: $\frac{15}{5} = \mathbf{3.00}$
- **Comparison**: SRTF reduced average waiting time from 3.80 to 3.00.

## F. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Open the interactive **[CPU Scheduling Lab](/labs/cpu-scheduling)** to run FCFS, SJF, SRTF, Priority, and Round Robin on custom process queues with instant Gantt replay.
"""

LESSONS_U1["multiprocessor-scheduling"] = """# Multiprocessor Scheduling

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
"""

LESSONS_U1["real-time-scheduling"] = """# Real-Time Scheduling

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Contrast hard real-time systems with soft real-time systems.
- Quantify real-time event latencies: Interrupt Latency and Dispatch Latency.
- Analyze priority-based real-time scheduling algorithms: Rate-Monotonic Scheduling (RMS) and Earliest-Deadline-First (EDF).
- Calculate schedulability bounds using Liu and Layland's theorem.

## B. Real-Time Latencies

```mermaid
flowchart LR
    Event["Real-Time Event Occurs"] --> IntLat["Interrupt Latency\n(Hardware interrupt + context save)"]
    IntLat --> DispLat["Dispatch Latency\n(Preemption + kernel release + context switch)"]
    DispLat --> Response["Real-Time Task Executes"]
    style IntLat fill:#FEE2E2,stroke:#EF4444
    style DispLat fill:#FFFBEB,stroke:#F59E0B
    style Response fill:#ECFDF5,stroke:#10B981
```

## C. Rate-Monotonic Scheduling (RMS)
- **Policy**: Static priority assignment based on task periodicity.
- **Rule**: Shorter period ($p$) $\rightarrow$ Higher priority. Longer period $\rightarrow$ Lower priority.
- **Liu & Layland Schedulability Bound**: For $N$ independent periodic tasks with execution times $C_i$ and periods $p_i$, the task set is guaranteed to be schedulable if:
  $$\sum_{i=1}^N \frac{C_i}{p_i} \le N (2^{1/N} - 1)$$
  - For $N=1$: Bound = $100\%$.
  - For $N=2$: Bound = $2(2^{1/2} - 1) \approx 82.8\%$.
  - For $N \rightarrow \infty$: Bound $\rightarrow \ln(2) \approx 69.3\%$.

## D. Earliest-Deadline-First (EDF) Scheduling
- **Policy**: Dynamic priority assignment.
- **Rule**: The task with the closest absolute deadline is assigned the highest priority.
- **Optimality**: Unlike RMS, EDF can theoretically achieve **100% CPU utilization** ($\sum \frac{C_i}{p_i} \le 1.0$) for periodic tasks without missing deadlines.
"""

# Save Unit 1 lessons
for tid, content in LESSONS_U1.items():
    out_path = os.path.join(LESSONS_DIR, f"{tid}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated Unit 1 lesson: {tid}.md ({len(content)} chars)")
