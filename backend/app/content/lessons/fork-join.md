# Fork–Join and Cobegin–Coend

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
