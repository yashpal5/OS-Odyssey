# Multithreading Models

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
