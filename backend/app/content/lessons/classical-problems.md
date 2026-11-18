# Classical Synchronization Problems

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Formulate and solve the Bounded-Buffer (Producer-Consumer) Problem using semaphores.
- Formulate and solve the Readers-Writers Problem, distinguishing between reader preference and writer starvation.
- Analyze the Dining Philosophers Problem and implement deadlock-free solutions.

## B. The Bounded-Buffer Problem (Producer-Consumer)
- **Shared Semaphores**:
  - `mutex = 1`: Protects buffer insertion/removal (mutual exclusion).
  - `empty = N`: Counts empty buffer slots (initialized to $N$).
  - `full = 0`: Counts filled buffer slots (initialized to $0$).

```c
// PRODUCER CODE
do {
    // produce an item in next_produced
    wait(empty);  // wait until at least 1 slot is free
    wait(mutex);  // lock buffer
    
    // add next_produced to buffer
    
    signal(mutex); // unlock buffer
    signal(full);  // signal that an item is available
} while (true);

// CONSUMER CODE
do {
    wait(full);   // wait until at least 1 item is filled
    wait(mutex);  // lock buffer
    
    // remove item from buffer into next_consumed
    
    signal(mutex); // unlock buffer
    signal(empty); // signal that a slot is free
    
    // consume next_consumed
} while (true);
```

> [!WARNING] Deadly Pitfall: Inverted Lock Order
> If a programmer accidentally writes `wait(mutex)` before `wait(empty)` in the producer code, and the buffer is full ($empty = 0$), the producer acquires the `mutex` and then blocks on `empty`. The consumer attempts to call `wait(mutex)` to consume an item, but blocks because the producer holds the mutex. **The system deadlocks!**

## C. The Dining Philosophers Problem
Five philosophers sit around a circular table with 5 bowls of rice and 5 chopsticks. A philosopher needs both adjacent chopsticks (left and right) to eat.
- If all five philosophers pick up their left chopstick simultaneously, all five are holding one chopstick and waiting for their right chopstick: **Circular Wait Deadlock!**
- **Solutions**:
  1. Allow at most 4 philosophers to sit at the table simultaneously.
  2. Require a philosopher to pick up chopsticks only if both are available (using monitors or atomic state checking).
  3. Asymmetric solution: Odd philosophers pick up left first, then right; even philosophers pick up right first, then left.
