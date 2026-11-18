# Threads & Concurrency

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
