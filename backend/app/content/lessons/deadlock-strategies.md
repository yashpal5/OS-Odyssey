# Deadlock Prevention, Avoidance, Detection & Recovery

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
