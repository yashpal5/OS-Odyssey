# Deadlock Detection & Recovery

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
