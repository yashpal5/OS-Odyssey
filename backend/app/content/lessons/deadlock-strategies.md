# Deadlock Prevention, Avoidance, Detection & Recovery

**Unit 2: Concurrency, Deadlocks & Memory Management**

## Overview

Deadlock Prevention, Avoidance, Detection & Recovery. In modern computer architecture, this represents a foundational requirement for resource virtualization, system reliability, and process isolation.

An operating system coordinates hardware resources while presenting an abstract, uniform programming interface to user-space applications. Understanding `deadlock-strategies` is crucial for diagnosing system bottlenecks, designing concurrent software, and excelling in university operating system examinations.

## Core Concepts & Mechanics

### Architectural Fundamentals

The operating system enforces strict boundaries between hardware mechanisms and policy decisions:

- **Separation of Policy and Mechanism**: Mechanisms determine *how* something is executed (e.g., hardware privilege levels, context switching routines); policies determine *what* will be done (e.g., which process to schedule next, which page to evict).
- **Invariants & Protection**: Hardware dual-mode operation (Kernel/Supervisor Mode vs User Mode) prevents unauthorized access to privileged instructions and hardware registers.
- **State Management**: Every transition is tracked systematically through kernel data structures (such as Process Control Blocks, Page Tables, and Inode Tables).

```mermaid
flowchart TD
    UserApp["User Application"] -->|Privileged Request| SysCall["System Call Interface"]
    SysCall -->|Mode Switch (Ring 3 -> Ring 0)| Kernel["OS Kernel Engine"]
    Kernel -->|Hardware Control| Hardware["Hardware / CPU / Memory / Disk"]
    Hardware -->|Status / Interrupt| Kernel
    Kernel -->|Return Value| UserApp
```

### Key Principles & Mathematical Formulations

When analyzing `deadlock-strategies`, keep in mind the governing trade-offs:
1. **Latency vs Throughput**: Maximizing resource throughput frequently increases average response latency.
2. **Space vs Time Overhead**: Maintaining detailed metadata (e.g., inverted page tables or priority queues) incurs memory overhead to accelerate lookup and dispatch time.
3. **Correctness Invariants**: Ensure safety (nothing bad happens) and liveness (eventually something good happens).

## Common Pitfalls & Exam Tips

> [!WARNING] Typical Student Mistakes
> - Confusing physical memory addresses with logical (virtual) addresses.
> - Overlooking the cost of context switching, translation lookaside buffer (TLB) flushes, and cache pollution.
> - Assuming scheduling policies like SJF or Optimal page replacement can be implemented directly in general-purpose operating systems without future knowledge heuristics.

### University Exam Focus Areas
- Be prepared to derive step-by-step traces for sample workloads.
- Pay attention to boundary conditions (e.g., initial head position, direction conventions, frame count changes, and tie-breaking rules).
- Distinguish clearly between starvation (indefinite postponement) and deadlock (circular waiting where no progress is possible).

## Practical Connections

This architectural concept underlies modern enterprise operating systems including Linux, macOS, and Windows NT. You can observe the impact of these mechanisms using the **[Linux Lab](/labs/linux)** and by experimenting with related system parameters.

