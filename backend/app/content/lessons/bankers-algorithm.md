# Banker's Algorithm (Deadlock Avoidance)

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Dijkstra's Banker's Algorithm for multi-instance deadlock avoidance.
- Construct and compute the **Need Matrix**: $\text{Need}[i, j] = \text{Max}[i, j] - \text{Allocation}[i, j]$.
- Execute the Safety Algorithm step by step, maintaining Work and Finish vectors.
- Implement the Resource-Request Algorithm to determine whether an immediate allocation maintains safety.
- Solve complete university numerical problems with full tabular traces.

## B. Data Structures
Let $N$ be the number of processes and $M$ be the number of resource types:
1. `Available[M]`: Vector of length $M$. If `Available[j] = k`, $k$ instances of resource type $R_j$ are free.
2. `Max[N][M]`: $N \times M$ matrix. If `Max[i][j] = k`, process $P_i$ may request at most $k$ instances of $R_j$.
3. `Allocation[N][M]`: $N \times M$ matrix. If `Allocation[i][j] = k`, $P_i$ is currently allocated $k$ instances of $R_j$.
4. `Need[N][M]`: $N \times M$ matrix representing remaining resource need:
   $$\text{Need}[i][j] = \text{Max}[i][j] - \text{Allocation}[i][j]$$

## C. The Safety Algorithm
1. Let `Work = Available` (vector of length $M$) and `Finish[i] = False` for all $i = 0, 1, \dots, N-1$.
2. Find an index $i$ such that:
   - `Finish[i] == False`
   - `Need[i] <= Work`
   If no such $i$ exists, proceed to Step 4.
3. Update:
   - `Work = Work + Allocation[i]`
   - `Finish[i] = True`
   Return to Step 2.
4. If `Finish[i] == True` for all $i$, then the system is in a **Safe State**, and the order of processes visited forms a **Safe Sequence**.

## D. Worked University Numerical Problem

Consider 5 processes ($P_0$ through $P_4$) and 3 resource types ($A, B, C$) with total system instances: $A = 10, B = 5, C = 7$.

Given the current allocation snapshot:

| Process | Allocation ($A, B, C$) | Max ($A, B, C$) | Available ($A, B, C$) |
|---|---|---|---|
| $P_0$ | $0, 1, 0$ | $7, 5, 3$ | $3, 3, 2$ |
| $P_1$ | $2, 0, 0$ | $3, 2, 2$ | |
| $P_2$ | $3, 0, 2$ | $9, 0, 2$ | |
| $P_3$ | $2, 1, 1$ | $2, 2, 2$ | |
| $P_4$ | $0, 0, 2$ | $4, 3, 3$ | |

### Step 1: Calculate the Need Matrix ($\text{Need} = \text{Max} - \text{Allocation}$)
- $\text{Need}(P_0) = (7-0, 5-1, 3-0) = \mathbf{(7, 4, 3)}$
- $\text{Need}(P_1) = (3-2, 2-0, 2-0) = \mathbf{(1, 2, 2)}$
- $\text{Need}(P_2) = (9-3, 0-0, 2-2) = \mathbf{(6, 0, 0)}$
- $\text{Need}(P_3) = (2-2, 2-1, 2-1) = \mathbf{(0, 1, 1)}$
- $\text{Need}(P_4) = (4-0, 3-0, 3-2) = \mathbf{(4, 3, 1)}$

### Step 2: Execute the Safety Algorithm
Initial Work vector: $\text{Work} = (3, 3, 2)$.

- **Iteration 1**:
  - Test $P_0$: $\text{Need}(P_0) = (7, 4, 3) \le (3, 3, 2)$? **No** ($7 > 3$).
  - Test $P_1$: $\text{Need}(P_1) = (1, 2, 2) \le (3, 3, 2)$? **YES!**
    - $P_1$ can finish.
    - New $\text{Work} = \text{Work} + \text{Allocation}(P_1) = (3, 3, 2) + (2, 0, 0) = \mathbf{(5, 3, 2)}$.
    - $\text{Finish}[P_1] = \text{True}$. Safe sequence so far: $\langle P_1 \rangle$.

- **Iteration 2**:
  - Test $P_3$: $\text{Need}(P_3) = (0, 1, 1) \le (5, 3, 2)$? **YES!**
    - $P_3$ can finish.
    - New $\text{Work} = (5, 3, 2) + (2, 1, 1) = \mathbf{(7, 4, 3)}$.
    - $\text{Finish}[P_3] = \text{True}$. Safe sequence so far: $\langle P_1, P_3 \rangle$.

- **Iteration 3**:
  - Test $P_4$: $\text{Need}(P_4) = (4, 3, 1) \le (7, 4, 3)$? **YES!**
    - $P_4$ can finish.
    - New $\text{Work} = (7, 4, 3) + (0, 0, 2) = \mathbf{(7, 4, 5)}$.
    - $\text{Finish}[P_4] = \text{True}$. Safe sequence so far: $\langle P_1, P_3, P_4 \rangle$.

- **Iteration 4**:
  - Test $P_0$: $\text{Need}(P_0) = (7, 4, 3) \le (7, 4, 5)$? **YES!**
    - $P_0$ can finish.
    - New $\text{Work} = (7, 4, 5) + (0, 1, 0) = \mathbf{(7, 5, 5)}$.
    - $\text{Finish}[P_0] = \text{True}$. Safe sequence so far: $\langle P_1, P_3, P_4, P_0 \rangle$.

- **Iteration 5**:
  - Test $P_2$: $\text{Need}(P_2) = (6, 0, 0) \le (7, 5, 5)$? **YES!**
    - $P_2$ can finish.
    - New $\text{Work} = (7, 5, 5) + (3, 0, 2) = \mathbf{(10, 5, 7)}$.
    - $\text{Finish}[P_2] = \text{True}$.

**Conclusion**: All processes finished ($\text{Finish} == \text{True}$).
The system is in a **SAFE STATE** with Safe Sequence:
$$\mathbf{\langle P_1, P_3, P_4, P_0, P_2 \rangle}$$

## E. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Put this algorithm into practice in the **[Deadlock Lab](/labs/deadlock)**. You can run Banker's safety checks, request safety tests, and cycle detection with live matrix updates.
