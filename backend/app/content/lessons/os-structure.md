# OS Structure & Services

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
        UserM1["User Apps"] -->|System Call| KernelSpace1["Kernel Mode (Single Address Space)
• Scheduler
• Virtual Memory
• File Systems
• Network Stack
• Device Drivers"]
        KernelSpace1 --> HW1["Hardware"]
        style KernelSpace1 fill:#FEE2E2,stroke:#EF4444
    end

    subgraph Microkernel["Microkernel Architecture (QNX / Mach)"]
        UserM2["User Apps"] <-->|IPC| FS["File Server (User)"]
        UserM2 <-->|IPC| Net["Net Driver (User)"]
        FS <-->|IPC| MK["Microkernel (Ring 0)
• IPC
• Basic Scheduling
• Low-level Memory"]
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
