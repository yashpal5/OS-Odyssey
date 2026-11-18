# Monitors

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
