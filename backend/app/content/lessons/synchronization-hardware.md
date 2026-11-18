# Synchronization Hardware

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand why modern out-of-order execution processors require hardware-level atomic instructions.
- Analyze the `TestAndSet` and `CompareAndSwap` atomic instructions.
- Explain spinlocks and evaluate their suitability on uniprocessor vs multiprocessor architectures.

## B. Atomic Instructions
> **Atomic Operation**: An operation that completes in a single uninterrupted step; it cannot be interrupted or seen in an intermediate state by other processor cores.

### 1. `TestAndSet` Instruction
```c
boolean TestAndSet(boolean *target) {
    boolean rv = *target;
    *target = true;
    return rv;
}
```
Executing mutual exclusion with `TestAndSet`:
```c
do {
    while (TestAndSet(&lock))
        ; // spin-wait
    
    // Critical Section
    
    lock = false;
    
    // Remainder Section
} while (true);
```

### 2. `CompareAndSwap` Instruction (CAS)
```c
int CompareAndSwap(int *value, int expected, int new_value) {
    int temp = *value;
    if (*value == expected)
        *value = new_value;
    return temp;
}
```

## C. Spinlocks: Pros and Cons
- **Advantage**: No context-switch overhead required to put a thread to sleep and wake it up. Ideal on multicore machines if the lock is held for very short durations.
- **Disadvantage**: **Busy Waiting**. Wastes CPU clock cycles spinning in a loop while waiting. Terrible on uniprocessor machines (a spinning process starves the lock holder from getting CPU time to release the lock).
