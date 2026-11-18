# Deadlock Characterization

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formally define a **Deadlock** in an operating system.
- Master the **Four Necessary Conditions for Deadlock** (Coffman's Conditions).
- Draw and evaluate Resource Allocation Graphs (RAG) with single vs multi-instance resource nodes.
- Understand why a cycle in a RAG is a necessary and sufficient condition for single-instance resources, but only a necessary condition for multi-instance resources.

## B. Formal Definitions
> **Deadlock**: A set of blocked processes each holding a resource and waiting to acquire a resource held by another process in the same set, such that no process can make progress or terminate.

## C. Coffman's Four Necessary Conditions for Deadlock
Deadlock can occur if and only if **all four** of the following conditions hold simultaneously:
1. **Mutual Exclusion**: At least one resource must be held in a non-shareable mode (only one process can use the resource at a time).
2. **Hold and Wait**: A process must currently be holding at least one resource while waiting to acquire additional resources that are held by other processes.
3. **No Preemption**: Resources cannot be forcibly preempted from a process; a resource can only be released voluntarily by the holding process after completing its task.
4. **Circular Wait**: A closed chain of processes $\{P_0, P_1, \dots, P_n\}$ exists such that $P_0$ is waiting for a resource held by $P_1$, $P_1$ is waiting for $P_2$, ..., and $P_n$ is waiting for a resource held by $P_0$.

## D. Resource Allocation Graph (RAG)
A directed bipartite graph $G = (V, E)$ where:
- $V = P \cup R$: Processes $P = \{P_1, \dots, P_n\}$ (circles) and Resources $R = \{R_1, \dots, R_m\}$ (rectangles with internal dots for instances).
- **Request Edge**: $P_i \rightarrow R_j$ (Process $P_i$ has requested an instance of $R_j$ and is currently waiting).
- **Assignment Edge**: $R_j \rightarrow P_i$ (An instance of resource $R_j$ has been allocated to process $P_i$).

```mermaid
flowchart LR
    P1((Process P1)) -->|Requests| R1[Resource R1]
    R1 -->|Allocated to| P2((Process P2))
    P2 -->|Requests| R2[Resource R2]
    R2 -->|Allocated to| P1
    style P1 fill:#FFF4ED,stroke:#EF6B3A
    style P2 fill:#FFF4ED,stroke:#EF6B3A
    style R1 fill:#EFF6FF,stroke:#2563EB
    style R2 fill:#EFF6FF,stroke:#2563EB
```

### Graph Rules & Theorems
1. **If the graph contains NO cycles**: The system is provably **deadlock-free**.
2. **If the graph contains a cycle and every resource has exactly ONE instance**: **Deadlock exists!** (Cycle is necessary and sufficient).
3. **If the graph contains a cycle but resources have MULTIPLE instances**: Deadlock **may or may not** exist (cycle is necessary, but not sufficient).
