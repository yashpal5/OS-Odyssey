# Page Replacement Algorithms & Belady's Anomaly

## A. Learning Objectives
- Master the fundamental need for Page Replacement when all physical memory frames are occupied.
- Trace reference strings through the four classical algorithms:
  1. **FIFO (First-In, First-Out)**
  2. **Optimal Page Replacement (OPT / MIN)**
  3. **LRU (Least Recently Used)**
  4. **Second-Chance / Clock Algorithm**
- Understand and demonstrate **Belady's Anomaly** (increasing frames leads to more page faults in FIFO).
- Contrast Stack Algorithms (LRU, Optimal) with non-stack algorithms.

## B. The Replacement Mechanism
When a page fault occurs and the free-frame list is empty, the OS must select a **victim frame** to evict.
1. If the victim page has been modified since being loaded, its **dirty bit (modify bit)** is 1, requiring it to be written back to disk.
2. If the dirty bit is 0, the page can be discarded immediately without disk write overhead.

```mermaid
flowchart LR
    Ref["Incoming Page Reference"] --> Check{"Page in Frame?"}
    Check -- Yes --> Hit["PAGE HIT<br/>Increment Hit Counter"]
    Check -- No --> Fault["PAGE FAULT<br/>Increment Fault Counter"]
    Fault --> Free{"Free Frame Available?"}
    Free -- Yes --> Load["Load page into free frame"]
    Free -- No --> Victim["Select Victim Frame<br/>(FIFO / LRU / Optimal)"]
    Victim --> Dirty{"Dirty Bit == 1?"}
    Dirty -- Yes --> WriteDisk["Write victim frame to swap disk"]
    Dirty -- No --> Discard["Discard victim frame"]
    WriteDisk --> Load
    Discard --> Load
```

## C. Algorithm Descriptions & Reference Tracing

### 1. FIFO (First-In First-Out)
- **Rule**: Evicts the page that has been in memory the longest (oldest arrival time), maintained via a simple FIFO queue.
- **Drawback**: Frequently accessed foundation pages (like standard runtime libraries) get repeatedly evicted simply because they were loaded early.
- **Belady's Anomaly**: FIFO can suffer from Belady's Anomaly where allocating more frames results in *more* page faults!

### 2. Optimal Page Replacement (OPT / MIN)
- **Rule**: Replace the page that will **not be used for the longest period of time in the future**.
- **Theoretical Baseline**: Guarantees the absolute lowest possible page fault rate for a fixed reference string.
- **Implementation Reality**: Cannot be implemented in general-purpose operating systems because the OS cannot foresee future page references. It is used as an ideal benchmark to evaluate practical algorithms.

### 3. LRU (Least Recently Used)
- **Rule**: Replace the page that has **not been used for the longest period in the past**.
- Uses past behavior as an approximation of the future (based on the Principle of Locality).
- **Stack Algorithm**: Belady's Anomaly **never** occurs in LRU because the set of pages in $n$ frames is always a subset of pages in $n+1$ frames.
- **Implementation**: Requires hardware assistance such as counters/logical clocks or a doubly linked stack updated on every memory reference.

---

## D. Comprehensive Worked Numerical Problem
> **Standard Exam Reference String**:
> $$7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1$$
> Number of physical frames = **3**. Compute Page Faults for FIFO, Optimal, and LRU.

### 1. FIFO Trace (3 Frames)
Reference: `7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1`

| Ref | Frame 1 | Frame 2 | Frame 3 | Status | Victim Evicted |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **7** | 7 | - | - | Fault | Initial load |
| **0** | 7 | 0 | - | Fault | Initial load |
| **1** | 7 | 0 | 1 | Fault | Initial load |
| **2** | 2 | 0 | 1 | Fault | 7 evicted |
| **0** | 2 | 0 | 1 | **Hit** | - |
| **3** | 2 | 3 | 1 | Fault | 0 evicted |
| **0** | 2 | 3 | 0 | Fault | 1 evicted |
| **4** | 4 | 3 | 0 | Fault | 2 evicted |
| **2** | 4 | 2 | 0 | Fault | 3 evicted |
| **3** | 4 | 2 | 3 | Fault | 0 evicted |
| **0** | 0 | 2 | 3 | Fault | 4 evicted |
| **3** | 0 | 2 | 3 | **Hit** | - |
| **2** | 0 | 2 | 3 | **Hit** | - |
| **1** | 0 | 1 | 3 | Fault | 2 evicted |
| **2** | 0 | 1 | 2 | Fault | 3 evicted |
| **0** | 0 | 1 | 2 | **Hit** | - |
| **1** | 0 | 1 | 2 | **Hit** | - |
| **7** | 7 | 1 | 2 | Fault | 0 evicted |
| **0** | 7 | 0 | 2 | Fault | 1 evicted |
| **1** | 7 | 0 | 1 | Fault | 2 evicted |

- **Total Page Faults (FIFO)**: **15 faults**
- **Total Hits**: **5 hits**
- **Fault Rate**: $15 / 20 = 75\%$

---

### 2. Optimal Trace (3 Frames)
| Ref | Frame 1 | Frame 2 | Frame 3 | Status | Victim (Farthest in Future) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **7** | 7 | - | - | Fault | Initial load |
| **0** | 7 | 0 | - | Fault | Initial load |
| **1** | 7 | 0 | 1 | Fault | Initial load |
| **2** | 2 | 0 | 1 | Fault | 7 (never used until end) |
| **0** | 2 | 0 | 1 | **Hit** | - |
| **3** | 2 | 0 | 3 | Fault | 1 (used much later) |
| **0** | 2 | 0 | 3 | **Hit** | - |
| **4** | 2 | 4 | 3 | Fault | 0 (0 needed at step 11) |
| **2** | 2 | 4 | 3 | **Hit** | - |
| **3** | 2 | 4 | 3 | **Hit** | - |
| **0** | 2 | 0 | 3 | Fault | 4 (never used again) |
| **3** | 2 | 0 | 3 | **Hit** | - |
| **2** | 2 | 0 | 3 | **Hit** | - |
| **1** | 1 | 0 | 3 | Fault | 2 (after 1 and 0) |
| **2** | 1 | 0 | 2 | Fault | 3 (never used again) |
| **0** | 1 | 0 | 2 | **Hit** | - |
| **1** | 1 | 0 | 2 | **Hit** | - |
| **7** | 7 | 0 | 2 | Fault | 1 (never used again) |
| **0** | 7 | 0 | 2 | **Hit** | - |
| **1** | 1 | 0 | 2 | Fault | 7 (never used again) |

- **Total Page Faults (Optimal)**: **9 faults**
- **Total Hits**: **11 hits**
- **Fault Rate**: $9 / 20 = 45\%$

---

### 3. LRU Trace (3 Frames)
| Ref | Frame 1 | Frame 2 | Frame 3 | Status | Victim (Least Recently Used) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **7** | 7 | - | - | Fault | Initial load |
| **0** | 7 | 0 | - | Fault | Initial load |
| **1** | 7 | 0 | 1 | Fault | Initial load |
| **2** | 2 | 0 | 1 | Fault | 7 (least recently used) |
| **0** | 2 | 0 | 1 | **Hit** | - |
| **3** | 2 | 0 | 3 | Fault | 1 (least recently used) |
| **0** | 2 | 0 | 3 | **Hit** | - |
| **4** | 4 | 0 | 3 | Fault | 2 (least recently used) |
| **2** | 4 | 0 | 2 | Fault | 3 (least recently used) |
| **3** | 4 | 3 | 2 | Fault | 0 (least recently used) |
| **0** | 0 | 3 | 2 | Fault | 4 (least recently used) |
| **3** | 0 | 3 | 2 | **Hit** | - |
| **2** | 0 | 3 | 2 | **Hit** | - |
| **1** | 1 | 3 | 2 | Fault | 0 (least recently used) |
| **2** | 1 | 3 | 2 | **Hit** | - |
| **0** | 1 | 0 | 2 | Fault | 3 (least recently used) |
| **1** | 1 | 0 | 2 | **Hit** | - |
| **7** | 7 | 0 | 2 | Fault | 1 (least recently used) |
| **0** | 7 | 0 | 2 | **Hit** | - |
| **1** | 7 | 0 | 1 | Fault | 2 (least recently used) |

- **Total Page Faults (LRU)**: **12 faults**
- **Total Hits**: **8 hits**
- **Fault Rate**: $12 / 20 = 60\%$

---

## E. Belady's Anomaly Demonstration
> **Belady's Anomaly**: For certain page replacement algorithms (such as FIFO), the page fault rate may *increase* as the number of allocated page frames increases.

Consider the classic reference string:
$$1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5$$

- **With 3 Frames (FIFO)**:
  - Total Page Faults = **9 faults**.
- **With 4 Frames (FIFO)**:
  - Sequence of frames:
    - `1` [1] (F)
    - `2` [1, 2] (F)
    - `3` [1, 2, 3] (F)
    - `4` [1, 2, 3, 4] (F)
    - `1` [1, 2, 3, 4] (H)
    - `2` [1, 2, 3, 4] (H)
    - `5` [5, 2, 3, 4] (F - replaces 1)
    - `1` [5, 1, 3, 4] (F - replaces 2)
    - `2` [5, 1, 2, 4] (F - replaces 3)
    - `3` [5, 1, 2, 3] (F - replaces 4)
    - `4` [4, 1, 2, 3] (F - replaces 5)
    - `5` [4, 5, 2, 3] (F - replaces 1)
  - Total Page Faults = **10 faults**!
- Adding a 4th frame increased faults from **9 to 10**!

## F. Exam Preparation Checklist
- [x] Prove why LRU does not suffer from Belady's Anomaly (Stack property: $M(m) \subseteq M(m+1)$).
- [x] Explain the Second-Chance (Clock) Algorithm using reference bits.
- [x] Differentiate between local vs global page replacement.
