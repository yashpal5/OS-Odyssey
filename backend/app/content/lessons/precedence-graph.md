# Precedence Graphs

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Define a Precedence Graph as a Directed Acyclic Graph (DAG) for concurrent task scheduling.
- Apply Bernstein's Conditions to determine whether two program statements can execute concurrently without data races.
- Construct precedence graphs from procedural statement sequences.

## B. Concepts & Formal Definitions
> **Precedence Graph**: A directed acyclic graph $G = (V, E)$ whose nodes $V = \{S_1, S_2, \dots, S_n\}$ represent computational statements and whose directed edges $(S_i, S_j) \in E$ signify that statement $S_i$ must complete execution before statement $S_j$ can begin.
>
> **Bernstein's Conditions**: Let $I(S_i)$ be the set of variables read by statement $S_i$ (Read Set / Input Set), and let $O(S_i)$ be the set of variables written or updated by statement $S_i$ (Write Set / Output Set). Statements $S_1$ and $S_2$ can execute concurrently and yield deterministic results if and only if:
> 1. $I(S_1) \cap O(S_2) = \emptyset$ (No Read-After-Write conflict)
> 2. $O(S_1) \cap I(S_2) = \emptyset$ (No Write-After-Read conflict)
> 3. $O(S_1) \cap O(S_2) = \emptyset$ (No Write-After-Write conflict)

## C. Worked Example: Precedence Graph Construction

Consider the following program statements:
- $S_1: a = x + y$
- $S_2: b = z + 1$
- $S_3: c = a - b$
- $S_4: w = c + 1$

Let us analyze the Input and Output sets:
- $I(S_1) = \{x, y\}$, $O(S_1) = \{a\}$
- $I(S_2) = \{z\}$, $O(S_2) = \{b\}$
- $I(S_3) = \{a, b\}$, $O(S_3) = \{c\}$
- $I(S_4) = \{c\}$, $O(S_4) = \{w\}$

Testing $S_1$ and $S_2$ with Bernstein's Conditions:
1. $I(S_1) \cap O(S_2) = \{x, y\} \cap \{b\} = \emptyset$
2. $O(S_1) \cap I(S_2) = \{a\} \cap \{z\} = \emptyset$
3. $O(S_1) \cap O(S_2) = \{a\} \cap \{b\} = \emptyset$
- All three conditions hold! Therefore, **$S_1$ and $S_2$ can execute concurrently in parallel**.
- However, $S_3$ requires inputs $a$ and $b$, which are outputs of $S_1$ and $S_2$. Thus, $S_3$ has incoming edges from both $S_1$ and $S_2$.
- $S_4$ requires $c$ from $S_3$. Thus, $S_4$ has an incoming edge from $S_3$.

```mermaid
flowchart TD
    S1["S1: a = x + y"] --> S3["S3: c = a - b"]
    S2["S2: b = z + 1"] --> S3
    S3 --> S4["S4: w = c + 1"]
    style S1 fill:#ECFDF5,stroke:#10B981
    style S2 fill:#ECFDF5,stroke:#10B981
    style S3 fill:#EFF6FF,stroke:#2563EB
    style S4 fill:#FFFBEB,stroke:#F59E0B
```

## D. Exam Preparation
- **Exam Question**: *State Bernstein's conditions for concurrency. Draw the precedence graph for the statements: $S_1: a = x + y; S_2: b = a * 2; S_3: c = a + 3; S_4: d = b + c$.* [6 Marks]
  - $S_1$ must run first. $S_2$ and $S_3$ can run concurrently after $S_1$. $S_4$ runs after both $S_2$ and $S_3$ finish.
