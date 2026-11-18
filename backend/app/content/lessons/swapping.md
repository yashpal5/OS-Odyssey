# Swapping

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Define swapping and explain its role in increasing the degree of multiprogramming.
- Calculate swap latency over secondary storage buses.
- Understand how mobile operating systems (Android, iOS) diverge from standard disk swapping.

## B. Concepts & Mechanics
> **Swapping**: A memory management technique where a temporarily idle process is moved from main memory to a backing store (Swap Space / Pagefile on disk), and later brought back into memory for continued execution.

- **Roll Out, Roll In**: Priority-based swapping where lower-priority processes are swapped out to allow higher-priority processes to load and execute.
- **Latency Formula**:
  $$\text{Swap Time} = \frac{\text{Process Memory Size}}{\text{Disk Transfer Rate}} + \text{Disk Seek Overhead}$$
  *Example*: Swapping a 500 MB process to a disk with a 100 MB/s transfer rate takes 5 seconds each way (10 seconds total context-switch delay). This is why modern operating systems swap pages (paging) rather than entire processes.
