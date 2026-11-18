# Semaphores

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Define Dijkstra's Counting Semaphore and Binary Semaphore (Mutex).
- Analyze the atomic primitives: `wait()` ($P$) and `signal()` ($V$).
- Understand the non-busy-waiting semaphore implementation with process waiting queues.
- Prevent common semaphore bugs: Deadlocks and Priority Inversion.

## B. Formal Definition & Operations
> **Semaphore**: A synchronization tool comprising an integer variable $S$ that, apart from initialization, is accessed only through two standard atomic operations: `wait()` and `signal()`.

```c
// wait() - historically called P() (from Dutch 'proberen', to test)
wait(S) {
    while (S <= 0)
        ; // busy wait
    S--;
}

// signal() - historically called V() (from Dutch 'verhogen', to increment)
signal(S) {
    S++;
}
```

### Types of Semaphores
1. **Binary Semaphore (Mutex Lock)**: $S$ can only take values $0$ or $1$. Initialized to $1$ to enforce mutual exclusion.
2. **Counting Semaphore**: $S$ can range over an unrestricted integer domain, representing the number of available identical resource instances.

## C. Non-Busy Waiting Implementation
To eliminate busy waiting, semaphores are implemented with a blocked process queue:
```c
typedef struct {
    int value;
    struct process *queue;
} semaphore;

void wait(semaphore *S) {
    S->value--;
    if (S->value < 0) {
        add this process to S->queue;
        block(); // invokes kernel scheduler
    }
}

void signal(semaphore *S) {
    S->value++;
    if (S->value <= 0) {
        remove a process P from S->queue;
        wakeup(P); // places P into ready queue
    }
}
```
- **Key Invariant**: When $S \rightarrow \text{value} < 0$, its absolute magnitude $|S \rightarrow \text{value}|$ denotes the **exact count of processes currently blocked** waiting on that semaphore.

## D. Worked Example: Semaphore Counting
**Problem**: A counting semaphore $S$ is initialized to $10$. Over a period, $15$ `wait(S)` operations and $8$ `signal(S)` operations are executed.
What is the final value of $S$, and how many processes are blocked?

**Step-by-Step Solution**:
- Initial Value: $S_0 = 10$.
- Each `wait()` decrements $S$ by 1: $10 - 15 = -5$.
- Each `signal()` increments $S$ by 1: $-5 + 8 = +3$.
- Final value of semaphore $S = \mathbf{+3}$.
- Number of blocked processes = $\mathbf{0}$ (since $S > 0$, 3 resources are currently available).
