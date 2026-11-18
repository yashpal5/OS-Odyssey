# Contiguous Memory Allocation

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Contiguous Memory Allocation with Fixed and Variable partitions.
- Master the dynamic storage allocation strategies: First-Fit, Best-Fit, and Worst-Fit.
- Distinguish between **Internal Fragmentation** and **External Fragmentation**.
- Analyze memory Compaction and the 50-percent rule.

## B. Dynamic Storage Allocation Strategies
When variable-sized memory holes are available:
1. **First-Fit**: Allocate the **first** hole from the beginning of memory that is large enough to satisfy the process. Fastest strategy.
2. **Best-Fit**: Search the **entire list** and allocate the **smallest** hole that is large enough. Leaves behind tiny unusable leftover holes.
3. **Worst-Fit**: Search the **entire list** and allocate the **largest** hole available. Leaves behind the largest leftover hole, which may be useful for subsequent processes.

## C. Fragmentation Definitions
> **External Fragmentation**: Total free memory space exists to satisfy a request, but the available space is broken into small non-contiguous blocks scattered across RAM.
>
> **Internal Fragmentation**: Unused memory that resides internal to a partition because memory was allocated in fixed block sizes larger than requested by the process.

## D. Worked Example: First-Fit, Best-Fit, Worst-Fit

Given memory partition holes in order: **100 KB, 500 KB, 200 KB, 300 KB, 600 KB**.
Process requests arrive in order: **212 KB, 417 KB, 112 KB, 426 KB**.

### 1. First-Fit Allocation:
- **P1 (212 KB)**: Fits in 500 KB hole. (Leftover: 288 KB).
- **P2 (417 KB)**: Fits in 600 KB hole. (Leftover: 183 KB).
- **P3 (112 KB)**: Fits in 288 KB hole. (Leftover: 176 KB).
- **P4 (426 KB)**: Must wait! Largest available hole is 300 KB. (Allocation fails!).

### 2. Best-Fit Allocation:
- **P1 (212 KB)**: Smallest sufficient hole is 300 KB. (Leftover: 88 KB).
- **P2 (417 KB)**: Smallest sufficient hole is 500 KB. (Leftover: 83 KB).
- **P3 (112 KB)**: Smallest sufficient hole is 200 KB. (Leftover: 88 KB).
- **P4 (426 KB)**: Smallest sufficient hole is 600 KB. (Leftover: 174 KB).
- **Result**: **All 4 processes are allocated successfully!**

### 3. Worst-Fit Allocation:
- **P1 (212 KB)**: Largest hole is 600 KB. (Leftover: 388 KB).
- **P2 (417 KB)**: Largest hole is 500 KB. (Leftover: 83 KB).
- **P3 (112 KB)**: Largest hole is 388 KB. (Leftover: 276 KB).
- **P4 (426 KB)**: Must wait! Largest available hole is 300 KB. (Allocation fails!).

## E. Interactive Lab Connection
> [!TIP] Hands-on Simulation Available
> Experiment with First-Fit, Best-Fit, and Worst-Fit dynamic partition placement in the **[Memory Allocation Lab](/labs/memory-allocation)**.
