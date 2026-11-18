"""
Build complete classroom-depth lessons for Unit 3:
1. virtual-memory
2. demand-paging
3. page-replacement
4. frame-allocation
5. thrashing
6. page-size
7. demand-segmentation
8. io-devices
9. buffering
10. device-allocation
11. disk-scheduling
12. disk-reliability
"""
import os
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

LESSONS_DIR = os.path.join("backend", "app", "content", "lessons")
os.makedirs(LESSONS_DIR, exist_ok=True)

LESSONS = {
    "virtual-memory": """# Virtual Memory: Architectural Foundations

## A. Learning Objectives
- Understand the core motivation behind Virtual Memory and the separation of user logical memory from physical memory.
- Contrast contiguous physical allocation constraints with the illusion of unbounded contiguous address spaces.
- Explain the benefits of Virtual Memory: increased degree of multiprogramming, execution of processes larger than physical RAM, reduced I/O for program loading, and efficient sharing via Copy-On-Write (COW).
- Comprehend the hardware and operating system structures required: MMU, page tables, valid/invalid protection bits, and backing store (swap space).

## B. Introduction & Motivation
In early operating systems, an entire executable binary had to be loaded into continuous physical RAM before execution could commence. This imposed severe restrictions:
1. **Size Limit**: A program larger than physical RAM could not execute without manual application-level overlays.
2. **Resource Inefficiency**: Large portions of program code (such as error-handling routines, obscure menu options, or large unallocated arrays) are rarely or never executed during a typical run.
3. **Low Multiprogramming**: Physical RAM quickly filled up with dormant code, limiting the number of concurrent processes and causing CPU underutilization during I/O waits.

**Virtual Memory** overcomes these limitations by separating the **logical address space** (the programmer's view of memory) from the **physical address space** (the actual DRAM frames installed on the motherboard).

## C. Formal Academic Definition
> **Virtual Memory**: A memory management capability of an operating system that uses hardware address translation (MMU) and secondary storage (swap/paging space) to present an illusion of a very large, contiguous, uniform main memory to user processes, allowing the execution of processes that may not be completely resident in physical RAM.

## D. Architecture & Visual Overview

```mermaid
flowchart TD
    subgraph Logical["User Virtual Address Space"]
        V0["Page 0: Code"]
        V1["Page 1: Data"]
        V2["Page 2: Heap"]
        V3["Page 3: Unused"]
        V4["Page 4: Stack"]
    end

    subgraph MMU["Memory Management Unit (MMU) & Page Table"]
        PT["Page Table<br/>0 -> Frame 3 [v]<br/>1 -> Frame 7 [v]<br/>2 -> Frame 1 [v]<br/>3 -> --- [i]<br/>4 -> Disk Block 89 [i]"]
    end

    subgraph Physical["Physical RAM (DRAM)"]
        F1["Frame 1: Heap"]
        F3["Frame 3: Code"]
        F7["Frame 7: Data"]
    end

    subgraph Disk["Backing Store (Swap Space / Disk)"]
        D89["Page 4: Stack (on disk)"]
        D_unmapped["Unallocated Pages"]
    end

    V0 --> PT
    V1 --> PT
    V2 --> PT
    V4 --> PT

    PT -->|Direct Translation| F3
    PT -->|Direct Translation| F7
    PT -->|Direct Translation| F1
    PT -.->|Page Fault Trap| D89
```

## E. Key Architectural Mechanisms
1. **Virtual Address Space Layout**:
   - Typically organized with Code and Data at the lowest addresses, growing upwards via the dynamic Heap.
   - The user Stack starts at the highest address and grows downwards towards the Heap.
   - The large unallocated gap between Heap and Stack costs **zero physical frames** until dynamically requested.
2. **Copy-on-Write (COW)**:
   - When `fork()` creates a child process, duplicating all physical pages is prohibitively slow.
   - COW allows parent and child to initially share the exact same physical frames marked as `read-only`.
   - If either process attempts to write to a page, a hardware protection fault traps to the OS kernel, which allocates a fresh frame, copies only that single page, and updates the writer's page table with write permission.
3. **Memory-Mapped Files**:
   - Treats disk file I/O as routine memory accesses by mapping disk blocks directly into the virtual address space.
   - Eliminates repetitive `read()` and `write()` system call overhead.

## F. Real-Life Analogy
> **Library Study Desk Analogy**:
> Imagine a student writing a comprehensive research dissertation requiring 50 reference textbooks (the total program size). The student's study desk can only physically hold 4 open textbooks at a time (physical RAM). 
> Without virtual memory, the student could only work if all 50 books fit on the desk simultaneously.
> With virtual memory, the student keeps only the 4 currently consulted books on the desk. When a citation requires an un-opened book, the student swaps an idle book back to the library shelf (disk swap space) and places the required volume onto the desk.

## G. Comparison: Pure Paging vs Virtual Memory Demand Paging

| Feature | Pure Physical Paging (Unit 2) | Demand Paging Virtual Memory (Unit 3) |
| :--- | :--- | :--- |
| **Residency Requirement** | 100% of pages must reside in RAM before execution | Only currently referenced pages must reside in RAM |
| **Max Process Size** | Limited strictly by physical RAM size | Limited only by CPU architecture pointer width (e.g., $2^{64}$ bytes) |
| **Degree of Multiprogramming** | Low (constrained by physical memory) | Significantly higher (only active working sets in RAM) |
| **Protection Bit Role** | Read / Write / Execute permissions | Valid (`v`) = in RAM; Invalid (`i`) = on disk / illegal |
| **I/O Overhead at Launch** | High (must load entire executable into memory) | Fast startup (loads initial entry-point page on demand) |

## H. University Exam Preparation
### Short-Answer Questions
1. *Define Virtual Memory and explain the role of the Valid-Invalid bit.*
   - **Answer**: Virtual Memory separates user logical memory from physical memory. The valid bit (`v`) signifies that the target page currently resides in physical RAM; an invalid bit (`i`) means either the address is outside the process address space or currently swapped out on disk.
2. *What is Copy-on-Write (COW) and how does it optimize `fork()`?*
   - **Answer**: COW allows parent and child processes to share physical frames read-only until one process writes. Only the modified page is duplicated, drastically reducing process creation latency and memory consumption.

### Long-Answer Exam Questions
- *Explain the architecture of Virtual Memory. Detail how logical address space is mapped to physical memory and backing store with a neat diagram.*
- *Discuss the advantages of Virtual Memory regarding process creation, memory sharing, and multiprogramming throughput.*
""",

    "demand-paging": """# Demand Paging & Effective Access Time (EAT)

## A. Learning Objectives
- Trace the complete 6-step lifecycle of a **Page Fault** trap from hardware interrupt to instruction restart.
- Understand the hardware requirements for demand paging: page table with valid/invalid bit, secondary swap storage, and instruction restart capability.
- Formulate and calculate **Effective Access Time (EAT)** given memory access time, page fault rate $p$, and page fault service time.
- Analyze the dramatic performance impact of minor increases in page fault frequency.

## B. The Demand Paging Principle: "Lazy Swapper"
Demand paging loads pages into physical RAM **only when they are referenced** during execution. A "lazy swapper" (pager) never swaps a page into memory unless that page will actually be accessed by the running instruction.

When a thread attempts to reference an address on a page not currently resident in physical memory:
1. The MMU examines the Page Table Entry (PTE).
2. It detects the `invalid` (`i`) bit.
3. The MMU raises a hardware interrupt / trap to the operating system kernel: a **Page Fault Trap**.

## C. Step-by-Step Page Fault Handling Procedure

```mermaid
sequenceDiagram
    autonumber
    actor CPU as CPU / Instruction
    participant MMU as MMU Hardware
    participant OS as OS Kernel (Trap Handler)
    participant Disk as Backing Store (Swap Disk)
    participant RAM as Physical RAM Frame

    CPU->>MMU: Reference Address (Load/Store)
    MMU-->>OS: Trap: Page Fault (Invalid Bit detected)
    OS->>OS: Check internal PCB table: Is address valid?
    Note over OS: If illegal reference -> Terminate process (SIGSEGV)
    OS->>RAM: Find free frame (or run Page Replacement)
    OS->>Disk: Issue Disk I/O read: Fetch page into free frame
    Disk-->>RAM: DMA Transfer completed
    Disk-->>OS: Interrupt: I/O finished
    OS->>MMU: Update Page Table (Set frame #, valid bit = v)
    OS->>CPU: Context switch back & Restart interrupted instruction
```

### Detailed Sequence:
1. **Memory Reference**: CPU issues a memory load or store to logical address $(p, d)$.
2. **Trap Detection**: MMU looks up page $p$. If PTE valid bit is `i`, a trap occurs.
3. **Validity Check**: OS verifies whether the address is a legitimate virtual memory location or an illegal access (segmentation violation).
4. **Locate Free Frame**: OS searches the free-frame list. If none are free, a **page replacement algorithm** is invoked to select a victim frame.
5. **Disk I/O Transfer**: The required page is scheduled for reading from swap space into the allocated physical frame. The calling process is placed into `WAITING` state while other processes use the CPU.
6. **Update Page Table**: Upon I/O completion interrupt, the OS updates the PTE with the physical frame number and flips the bit to `v` (valid).
7. **Instruction Restart**: The process transitions to `READY`, resumes execution, and restarts the instruction that caused the trap.

## D. Effective Access Time (EAT) Mathematical Model

Let:
- $ma$: Memory Access Time (typically 10 ns to 200 ns).
- $p$: Page Fault Probability / Rate ($0 \\le p \\le 1$).
- $PFT$: Page Fault Service Time (typically 5 ms to 25 ms, encompassing disk seek, rotational latency, transfer, and context switch).

$$\\text{EAT} = (1 - p) \\times ma + p \\times \\text{Page Fault Service Time}$$

Where:
$$\\text{Page Fault Service Time} = \\text{Interrupt Overhead} + \\text{Disk Read Time} + \\text{Restart Overhead}$$

## E. Step-by-Step Solved Numerical Problems

### Problem 1: Standard EAT Calculation
> **Question**: Suppose physical memory access time is $ma = 100\\text{ ns}$, and the average page fault service time is $PFT = 8\\text{ ms} = 8,000,000\\text{ ns}$. If 1 out of every 10,000 memory accesses causes a page fault, calculate the Effective Access Time (EAT) and the performance slowdown factor.

**Solution**:
1. Identify the given parameters:
   - $ma = 100\\text{ ns}$
   - $PFT = 8,000,000\\text{ ns}$
   - $p = \\frac{1}{10,000} = 0.0001$
2. Apply the EAT formula:
   $$\\text{EAT} = (1 - p) \\times ma + p \\times PFT$$
   $$\\text{EAT} = (1 - 0.0001) \\times 100 + 0.0001 \\times 8,000,000$$
   $$\\text{EAT} = 0.9999 \\times 100 + 800$$
   $$\\text{EAT} = 99.99 + 800 = 899.99\\text{ ns} \\approx 900\\text{ ns}$$
3. Compute slowdown factor:
   $$\\text{Slowdown} = \\frac{\\text{EAT}}{ma} = \\frac{900\\text{ ns}}{100\\text{ ns}} = 9\\times$$
   *A page fault rate of only 0.01% slows down memory access by 900%!*

---

### Problem 2: Maximum Acceptable Page Fault Rate for Target Degradation
> **Question**: If normal memory access time is $200\\text{ ns}$ and page fault service time is $20\\text{ ms} = 20,000,000\\text{ ns}$, what is the maximum acceptable page fault rate $p$ to allow no more than a $10\\%$ performance degradation?

**Solution**:
1. Maximum allowable $\\text{EAT} = 200\\text{ ns} + 10\\% \\times 200\\text{ ns} = 220\\text{ ns}$.
2. Set up equation:
   $$220 = (1 - p) \\times 200 + p \\times 20,000,000$$
   $$220 = 200 - 200p + 20,000,000p$$
   $$20 = p \\times (20,000,000 - 200) \\approx 20,000,000p$$
   $$p = \\frac{20}{20,000,000} = 10^{-6} = 0.000001$$
3. **Conclusion**: To keep performance loss under 10%, fewer than **1 in every 1,000,000 accesses** can trigger a page fault!

## F. Exam Preparation & Review Questions
1. *Why must the CPU support instruction restart for demand paging to work?*
   - If an instruction faults midway through execution (e.g., an MVC block copy that faults across page boundaries), the CPU must be able to restore registers and program counter to the state before the instruction started.
2. *State the components of Page Fault Service Time.*
   - Servicing page fault trap, context switch to OS pager, searching for page on disk, read disk block into frame via DMA, wait in I/O queue, disk read interrupt handling, updating PTE, and context switch back to user process.
""",

    "page-replacement": """# Page Replacement Algorithms & Belady's Anomaly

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
- **Fault Rate**: $15 / 20 = 75\\%$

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
- **Fault Rate**: $9 / 20 = 45\\%$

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
- **Fault Rate**: $12 / 20 = 60\\%$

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
- [x] Prove why LRU does not suffer from Belady's Anomaly (Stack property: $M(m) \\subseteq M(m+1)$).
- [x] Explain the Second-Chance (Clock) Algorithm using reference bits.
- [x] Differentiate between local vs global page replacement.
""",

    "frame-allocation": """# Allocation of Frames & Global vs Local Replacement

## A. Learning Objectives
- Formulate how the operating system partitions physical memory frames among competing processes.
- Understand the architectural constraints that govern the **Minimum Number of Frames** required per process.
- Calculate frame distributions using **Equal Allocation** vs **Proportional Allocation**.
- Differentiate between **Global Replacement** and **Local Replacement** policies.

## B. Minimum & Maximum Number of Frames
An operating system cannot assign arbitrarily few frames to a process.
1. **Minimum Frame Allocation**:
   - Dictated strictly by the computer's CPU instruction-set architecture (ISA).
   - A single instruction may reference multiple memory operands simultaneously (e.g., an indirect addressing move instruction requires 1 frame for the instruction, 1 frame for the pointer, and 1 frame for the operand).
   - If fewer frames are allocated than the worst-case single instruction requirement, an instruction can never complete, trapping in an infinite page fault loop!
2. **Maximum Frame Allocation**:
   - Bounded by total available physical memory frames.

## C. Frame Allocation Strategies

### 1. Equal Allocation
Given $m$ total available frames and $n$ running processes, each process receives an equal share:
$$s_i = \\lfloor \\frac{m}{n} \\rfloor$$

*Drawback*: A tiny utility command like `cat` gets the same frame quota as a massive database engine or compiler, causing severe internal frame waste for the small utility and paging starvation for the large engine.

### 2. Proportional Allocation
Frames are allocated dynamically in direct proportion to each process's virtual memory footprint $s_i$.
Let:
- $p_i$: Virtual memory size of process $P_i$.
- $S = \\sum_{i=1}^n p_i$: Sum of all processes' virtual memory demands.
- $m$: Total available physical frames.

The allocation $a_i$ for process $P_i$ is:
$$a_i = \\lfloor \\frac{p_i}{S} \\times m \\rfloor$$

---

## D. Step-by-Step Solved Problem
> **Exam Problem**: Suppose total physical RAM has 140 frames. The OS kernel reserves 20 frames for its own data structures. There are three concurrent user processes with virtual memory demands:
> - $P_1 = 120$ pages
> - $P_2 = 180$ pages
> - $P_3 = 300$ pages
> Calculate the number of frames allocated to each process under (a) Equal Allocation, and (b) Proportional Allocation.

**Solution**:
1. Available user frames: $m = 140 - 20 = 120\\text{ frames}$.
2. Total demand:
   $$S = p_1 + p_2 + p_3 = 120 + 180 + 300 = 600\\text{ pages}$$

**(a) Equal Allocation**:
$$s_1 = s_2 = s_3 = \\frac{120}{3} = 40\\text{ frames each}$$

**(b) Proportional Allocation**:
- For $P_1$:
  $$a_1 = \\frac{120}{600} \\times 120 = 0.20 \\times 120 = 24\\text{ frames}$$
- For $P_2$:
  $$a_2 = \\frac{180}{600} \\times 120 = 0.30 \\times 120 = 36\\text{ frames}$$
- For $P_3$:
  $$a_3 = \\frac{300}{600} \\times 120 = 0.50 \\times 120 = 60\\text{ frames}$$

Verification: $24 + 36 + 60 = 120\\text{ frames}$. Every frame is accounted for.

---

## E. Global vs Local Page Replacement

| Dimension | Global Replacement | Local Replacement |
| :--- | :--- | :--- |
| **Victim Selection Pool** | Any frame across any process in the entire system | Only frames currently allocated to the faulting process |
| **Process Autonomy** | One ill-behaved process can steal frames and degrade others | Each process's page-fault rate is isolated from external interference |
| **System Throughput** | Generally higher throughput because active processes grab frames dynamically | Can underutilize memory if a process receives too many idle frames |
| **Thrashing Susceptibility** | High (thrashing cascades rapidly across all processes) | Low (thrashing is contained strictly within the offending process) |

## F. Quick Revision Points
- Minimum frame count is an **architectural necessity** (governed by addressing modes).
- Proportional allocation prevents small processes from hoarding frames.
- High-priority processes can be allocated extra frames to minimize I/O stalls during critical execution.
""",

    "thrashing": """# Thrashing: Causes, Detection & Working-Set Model

## A. Learning Objectives
- Formulate the phenomenon and primary causes of **Thrashing**.
- Analyze the catastrophic collapse of CPU utilization when the degree of multiprogramming is increased beyond system capacity.
- Explain the **Locality Model** of program execution.
- Master the **Working-Set Model** and **Page-Fault Frequency (PFF)** control strategies.

## B. Formal Definition & The Thrashing Spiral
> **Thrashing**: A state in an operating system where the system spends significantly more time servicing page faults and swapping pages back and forth between RAM and secondary storage than executing productive instructions.

```mermaid
flowchart TD
    A["Increase Degree of Multiprogramming"] --> B["Physical Frames Divided into Smaller Quotas"]
    B --> C["Processes Lack Sufficient Frames for Localities"]
    C --> D["Page Fault Rate Climbs Drastically"]
    D --> E["Processes Block in Disk I/O Wait Queue"]
    E --> F["CPU Utilization Drops to Near Zero"]
    F --> G["OS Scheduler Incorrectly Concludes CPU is Idle"]
    G -->|Disaster Feedback Loop| A
```

### Why the Spiral Occurs:
1. The CPU scheduler monitors CPU load.
2. When CPU utilization drops (because all processes are stalled waiting for disk I/O to resolve page faults), the naive scheduler assumes the system is underloaded.
3. It launches *more* concurrent processes, further reducing the frames per process.
4. Page faults surge exponentially, the disk queue becomes completely saturated, and CPU throughput collapses to near zero.

---

## C. The Locality Principle
A process does not reference memory uniformly at random; rather, it adheres to the **Principle of Locality**:
- **Temporal Locality**: If an address is accessed, it will likely be accessed again soon (e.g., tight loop counter, accumulator).
- **Spatial Locality**: If an address is accessed, nearby addresses will likely be accessed soon (e.g., sequential array traversal, consecutive instruction fetch).

A **locality** is a set of pages that are actively used together. If the OS allocates fewer frames than the size of the current locality, the process **will thrash**.

---

## D. Working-Set Model (Peter Denning)
The Working-Set Model tracks the dynamic memory locality of each process using a sliding window parameter $\\Delta$ (Working-Set Window).

1. **Definition**: The **Working Set** $WS_i(t)$ of process $P_i$ at time $t$ is the set of distinct pages referenced in the most recent $\\Delta$ page references.
2. **Working Set Size ($WSS_i$)**: The number of unique pages in $WS_i(t)$.
3. **Total Memory Demand**:
   $$D = \\sum_{i=1}^n WSS_i$$
4. **Thrashing Prevention Condition**:
   - If $D > m$ (total physical frames available), **thrashing is inevitable**.
   - **OS Action**: When $D > m$, the OS **suspends (swaps out)** an entire process, releasing all its frames to remaining processes until $D \\le m$.

```mermaid
flowchart LR
    subgraph References["Reference String Stream"]
        R["... 2 6 1 5 7 7 7 7 5 1"]
    end
    subgraph Window["Sliding Window Delta = 10"]
        W["{ 1, 2, 5, 6, 7 }"]
    end
    References --> Window
    Window --> Calc["WSS = 5 frames needed"]
```

---

## E. Page-Fault Frequency (PFF) Strategy
A direct, lightweight alternative to tracking the working set window:
- Establish an **Upper Bound** and a **Lower Bound** on the page fault rate.
- If Page Fault Rate $>$ Upper Threshold: The process is thrashing $\\rightarrow$ **Allocate more frames**.
- If Page Fault Rate $<$ Lower Threshold: The process has excess memory $\\rightarrow$ **Reclaim unused frames**.

```mermaid
xychart-beta
    title "CPU Utilization vs Degree of Multiprogramming"
    x-axis ["Low", "Moderate", "Optimal", "High", "Excessive (Thrashing)"]
    y-axis "CPU Utilization (%)" 0 --> 100
    line [15, 60, 92, 40, 5]
```

## F. Exam Preparation Checklist
1. *What causes thrashing in an operating system?*
   - Occurs when total working-set demands of all running processes exceed total physical RAM ($D > m$).
2. *How does the Working-Set Model prevent thrashing?*
   - By ensuring a process is only scheduled if its entire working set fits into RAM. If total demand exceeds capacity, low-priority processes are temporarily suspended.
""",

    "page-size": """# Page Size Considerations & Hardware Influences

## A. Learning Objectives
- Evaluate the trade-offs involved in choosing physical Page Size ($4\\text{ KB}$, $2\\text{ MB}$, $1\\text{ GB}$).
- Analyze the impact of page size on internal fragmentation, page table size, I/O efficiency, and locality.
- Explain the role of **TLB Reach** and modern **Huge Pages**.

## B. Architectural Trade-offs in Page Size Selection

| Factor | Favors Small Page Size | Favors Large Page Size |
| :--- | :--- | :--- |
| **Internal Fragmentation** | **Small Pages**: On average, only $\\frac{1}{2}$ page wasted per segment. | **Large Pages**: Large wasted padding on the last page. |
| **Page Table Overhead** | **Disadvantage**: Massive page tables required to map physical space. | **Large Pages**: Vastly smaller page tables, saving kernel memory. |
| **I/O Transfer Efficiency** | **Disadvantage**: Many disk seek overheads for tiny chunks. | **Large Pages**: High disk transfer throughput (seek time dominates). |
| **Locality of Reference** | **Small Pages**: Fine-grained matching of working sets without pulling irrelevant code. | **Disadvantage**: Pulls unreferenced data into memory, polluting frames. |
| **TLB Coverage** | **Disadvantage**: Standard 64-entry TLB covers only $64 \\times 4\\text{ KB} = 256\\text{ KB}$. | **Large Pages**: 64 entries of $2\\text{ MB}$ cover $128\\text{ MB}$ of memory! |

## C. Mathematical Model: Optimal Page Size Calculation
Let:
- $s$: Average process size (bytes).
- $p$: Page size (bytes).
- $e$: Page table entry size (typically 4 to 8 bytes).

The total memory overhead per process is:
$$f(p) = \\frac{s}{p} \\times e + \\frac{p}{2}$$
*(First term = Page Table Size; Second term = Average Internal Fragmentation)*

To find the minimum overhead, differentiate with respect to $p$ and set to 0:
$$f'(p) = -\\frac{s \\times e}{p^2} + \\frac{1}{2} = 0 \\implies p^2 = 2 s e \\implies p = \\sqrt{2 s e}$$

### Solved Example:
If average process size $s = 4\\text{ MB} = 4,194,304\\text{ bytes}$ and PTE size $e = 8\\text{ bytes}$:
$$p = \\sqrt{2 \\times 4,194,304 \\times 8} = \\sqrt{67,108,864} = 8,192\\text{ bytes} = 8\\text{ KB}$$

## D. Modern Huge Pages & TLB Reach
- **TLB Reach**: Total amount of memory accessible directly through the TLB without incurring an extra memory walk:
  $$\\text{TLB Reach} = \\text{Number of TLB Entries} \\times \\text{Page Size}$$
- For database servers with 64 GB working sets, standard 4 KB pages cause massive TLB misses. Linux supports **Transparent Huge Pages (THP)** of 2 MB and 1 GB sizes, expanding TLB reach by $500\\times$.
""",

    "demand-segmentation": """# Demand Segmentation

## A. Learning Objectives
- Understand the principles of **Demand Segmentation** where variable-sized logical segments are loaded on demand.
- Compare the advantages and complexities of Demand Segmentation versus Demand Paging.
- Explain the role of the Segment Descriptor table (Base, Limit, Valid bit, Protection bits).

## B. Principles of Demand Segmentation
While demand paging divides memory into rigid fixed-size blocks (pages), **Demand Segmentation** reflects the programmer's logical view of code modules, functions, data arrays, and stacks:
- Each segment has a **base address** and a **variable length (limit)**.
- Segments are not loaded into memory until referenced.
- When an instruction references an address in segment $s$ with valid bit = `0`, a **Segment Fault Trap** occurs.

## C. Comparison: Demand Paging vs Demand Segmentation

| Characteristic | Demand Paging | Demand Segmentation |
| :--- | :--- | :--- |
| **Unit of Transfer** | Fixed-size blocks (e.g., 4 KB) | Variable-sized logical units |
| **Programmer Awareness** | Completely transparent to programmer | Matches programmer's modular code view |
| **External Fragmentation** | Completely eliminated | Severe (variable sized holes need compaction) |
| **Internal Fragmentation** | Minor (last page only) | Zero internal fragmentation |
| **Hardware Complexity** | High (Page Tables, Inverted tables, TLB) | High (Segment tables with base/limit/protection checks) |
| **Protection & Sharing** | Per-page basis | Cleanly aligned with logical boundaries (e.g., Shared Library) |

## D. Segment Fault Handling
1. CPU verifies logical offset $d < \\text{Limit}$. If $d \\ge \\text{Limit}$, raise a segmentation violation trap.
2. Check valid bit in Segment Table Entry. If invalid:
   - Trap to OS: Segment Fault.
   - Allocate contiguous memory of size $\\text{Limit}$ (using First Fit/Best Fit).
   - If no contiguous chunk is available, run compaction or segment replacement.
   - Load segment from secondary storage.
   - Set base address and valid bit to 1, then restart instruction.
""",

    "io-devices": """# I/O Devices & Device Management

## A. Learning Objectives
- Classify I/O devices by data transfer mode (Block vs Character), access method (Sequential vs Random), and sharing mode (Dedicated vs Shared vs Virtual).
- Contrast the three fundamental I/O control mechanisms:
  1. **Programmed I/O (Polling / Busy-Waiting)**
  2. **Interrupt-Driven I/O**
  3. **Direct Memory Access (DMA)**
- Explain the role of Device Controllers and Device Drivers in abstracting diverse hardware interfaces.

## B. Device Classifications

```mermaid
flowchart TD
    IO["Operating System I/O Subsystem"] --> Block["Block Devices<br/>(Transfers fixed blocks, e.g., Disks, SSDs)"]
    IO --> Char["Character Devices<br/>(Byte streams, e.g., Keyboards, Mice, Serial)"]
    IO --> Net["Network Devices<br/>(Socket interfaces, packet-oriented)"]
```

1. **Dedicated Devices**: Allocated to only one process at a time until released (e.g., Plotter, Tape Drive).
2. **Shared Devices**: Multiple processes can interleave operations concurrently without interference (e.g., Hard Disk, SSD).
3. **Virtual Devices**: Dedicated devices converted into shared devices through spooling (e.g., Virtual Spooled Printer).

---

## C. The Three I/O Transfer Techniques

```mermaid
sequenceDiagram
    autonumber
    participant CPU
    participant Controller as Device Controller
    participant RAM as Main Memory (RAM)

    Note over CPU,Controller: 1. Programmed I/O (Busy Waiting)
    CPU->>Controller: Issue Command (Read Byte)
    loop While Busy Bit == 1
        CPU->>Controller: Poll Status Register (Wastes CPU Cycles!)
    end
    Controller->>CPU: Return Data Byte

    Note over CPU,Controller: 2. Interrupt-Driven I/O
    CPU->>Controller: Issue Command & Context Switch to Other Process
    Note over Controller: Device executes transfer asynchronously...
    Controller->>CPU: Raise Hardware Interrupt (IRQ)
    CPU->>CPU: Execute Interrupt Service Routine (ISR)

    Note over CPU,RAM: 3. Direct Memory Access (DMA)
    CPU->>Controller: Setup DMA (Source, Dest, Byte Count)
    Note over Controller,RAM: Controller transfers entire block directly to RAM!
    Controller->>RAM: DMA Block Transfer (No CPU intervention per byte)
    Controller->>CPU: Interrupt: "Entire Block Transfer Complete"
```

## D. Direct Memory Access (DMA) Architecture
For high-speed block devices (NVMe, SATA, Gigabit Ethernet), interrupting the CPU for every single byte causes intolerable interrupt overhead.
- **DMA Controller (DMAC)** takes control of the system memory bus ("cycle stealing").
- The CPU writes 4 parameters to the DMAC:
  1. Command (Read/Write).
  2. Device address.
  3. Memory buffer start address.
  4. Number of bytes to transfer.
- The DMAC transfers the entire block directly to/from RAM independently of the CPU.
- Exactly **one single interrupt** is delivered to the CPU when the full transfer finishes.

## E. Comparison Table: I/O Techniques

| Dimension | Programmed I/O | Interrupt-Driven I/O | Direct Memory Access (DMA) |
| :--- | :--- | :--- | :--- |
| **CPU Involvement** | 100% busy-waiting | Involved on every byte / word transfer | Involved only at start and end of block |
| **Data Rate** | Very slow | Moderate | Very high (bus bandwidth) |
| **Hardware Complexity** | Minimal | Requires Interrupt Controller | Requires DMA Controller hardware |
| **Typical Use Case** | Embedded sensor polling | Keyboard, serial ports | Hard drives, SSDs, NICs |
""",

    "buffering": """# Buffering, Caching & Spooling

## A. Learning Objectives
- Formulate the rationale for I/O Buffering in smoothing speed mismatches, transfer-size mismatches, and copy semantics.
- Compare **Single Buffering**, **Double Buffering (Ping-Pong)**, and **Circular Buffering**.
- Differentiate between **Buffering**, **Caching**, and **Spooling**.

## B. Why Buffering is Essential
A buffer is a temporary memory area in RAM used to hold data being transferred between two devices or between an application and an I/O device.
1. **Speed Mismatch**: A fast CPU generates data at gigabytes per second, while a network socket or disk writes at megabytes per second. Buffering decouples their speeds.
2. **Transfer Size Mismatch**: An application writes records of 43 bytes, but the disk subsystem transfers in 4096-byte blocks. Buffers assemble and dissemble fragments.
3. **Copy Semantics**: When `write(buf)` returns, the application is free to immediately overwrite `buf` in user space because the OS copied it to an internal kernel buffer.

---

## C. Buffering Strategies & Timing Equations

```mermaid
flowchart TD
    subgraph Single["Single Buffering"]
        S1["Device transfers to OS Buffer"] --> S2["OS Buffer copied to User Space"]
    end
    subgraph Double["Double Buffering (Ping-Pong)"]
        D1["Buffer A fills from Device"] -.->|Swaps| D2["Buffer B drains to User App"]
    end
    subgraph Circular["Circular Buffering"]
        C1["Queue of N Buffers for bursty producer-consumer flows"]
    end
```

Let:
- $T$: Time required to read an I/O block into the buffer.
- $C$: Time required by the CPU to process the block.
- $M$: Time required to copy the buffer to user memory.

### 1. No Buffering:
$$\\text{Time per block} = T + C$$

### 2. Single Buffering:
$$\\text{Time per block} = \\max(T, C) + M$$

### 3. Double Buffering:
While the I/O device fills Buffer A, the CPU processes Buffer B.
$$\\text{Time per block} = \\max(T, C)$$
*(Provided $M \\ll C$, memory copy overlaps completely)*

---

## D. Buffering vs Caching vs Spooling

| Concept | Purpose | Underlying Mechanism | Persistence / Visibility |
| :--- | :--- | :--- | :--- |
| **Buffering** | Handles speed and size mismatches between producer and consumer. | Temporary holding area in RAM. | Data is transient; discarded once consumed. |
| **Caching** | Speeds up repeated accesses to frequently referenced data. | Keeps duplicate copies in fast memory. | Holds copies; retains data for future hits. |
| **Spooling** | Virtualizes dedicated sequential devices for multi-user access. | Queues jobs onto disk temporary files. | Disk files held until physical device is free. |

> **Spooling** (*Simultaneous Peripheral Operations On-Line*): Classic example is the printer daemon `cupsd`. Multiple users print simultaneously; the OS writes jobs to `/var/spool/cups/` on disk, feeding the printer sequentially without locking applications.
""",

    "device-allocation": """# Device Allocation & Control Unit Tables

## A. Learning Objectives
- Master how the operating system manages and allocates peripheral devices, control units, and communication channels.
- Trace the hierarchy of I/O structures: Device Table, Control Unit Table, Channel Table.
- Distinguish between Static and Dynamic Device Allocation policies and their relationship to system deadlocks.

## B. Device Allocation Hierarchy
To communicate with a hardware device, an operating system must establish an unobstructed data path across three architectural layers:

```mermaid
flowchart LR
    Dev["Peripheral Device<br/>(e.g., Disk Drive)"] --> CU["Device Control Unit<br/>(e.g., Disk Controller)"]
    CU --> Chan["I/O Channel / Bus<br/>(e.g., PCIe Bus / Channel)"]
    Chan --> RAM["System RAM / CPU"]
```

### OS Data Tables:
1. **Device Table (DCT - Device Control Table)**: One entry per physical device, storing device status (idle, busy), queue of waiting process requests, and pointer to its control unit.
2. **Control Unit Table (UCT - Unit Control Table)**: Tracks controller status and queue of devices waiting for that controller.
3. **Channel Table (CCT - Channel Control Table)**: Tracks state of multiplexer / selector channels connecting controllers to system bus.

---

## C. Allocation Strategies & Deadlock Hazards
1. **Static Allocation**:
   - The device is allocated exclusively to the process before execution begins and retained until the process completes.
   - **Advantage**: Simple, prevents deadlock during execution.
   - **Disadvantage**: Massive resource inefficiency; other processes are blocked even when the device is idle.
2. **Dynamic Allocation**:
   - Devices are allocated dynamically upon specific system call requests (`open()`, `ioctl()`) and released when closed.
   - **Advantage**: High device utilization.
   - **Disadvantage**: Introduces the risk of **Deadlock** (e.g., Process A holds Tape 1 and requests Tape 2, while Process B holds Tape 2 and requests Tape 1).
""",

    "disk-scheduling": """# Disk Scheduling Algorithms

## A. Learning Objectives
- Formulate the primary mechanical components of Hard Disk Drives: platters, read/write heads, tracks, sectors, and cylinders.
- Dissect the three components of disk access latency: Seek Time, Rotational Latency, and Transfer Time.
- Master and trace the 6 classical disk scheduling algorithms:
  1. **FCFS (First-Come, First-Served)**
  2. **SSTF (Shortest Seek Time First)**
  3. **SCAN (Elevator Algorithm)**
  4. **C-SCAN (Circular SCAN)**
  5. **LOOK**
  6. **C-LOOK**
- Calculate total head movement (cylinders) and evaluate starvation risks.

## B. Magnetic Disk Geometry & Access Latency

```mermaid
flowchart TD
    Total["Total Disk Access Latency"] --> Seek["1. Seek Time<br/>(Arm moves head to correct cylinder)"]
    Total --> Rot["2. Rotational Latency<br/>(Platter spins sector under head)"]
    Total --> Trans["3. Transfer Time<br/>(Bits read/written from sector)"]
```

$$\\text{Total Access Time} = \\text{Seek Time} + \\text{Rotational Latency} + \\text{Transfer Time}$$
- **Seek Time** dominates magnetic disk performance (typically 3 ms to 10 ms).
- **Disk scheduling algorithms optimize seek time** by ordering pending cylinder requests.

---

## C. Comprehensive Worked Numerical Problem
> **Standard Exam Request Queue**:
> $$98, 183, 37, 122, 14, 124, 65, 67$$
> - Disk Range: Cylinders $0$ to $199$.
> - Initial Head Position: **Cylinder 53**.
> - For SCAN / C-SCAN / LOOK / C-LOOK: Moving **towards higher cylinders (upwards)**.
> Calculate Total Head Movement (in cylinders) for each algorithm.

### 1. FCFS (First-Come, First-Served)
Requests served in exact arrival order:
$53 \\rightarrow 98 \\rightarrow 183 \\rightarrow 37 \\rightarrow 122 \\rightarrow 14 \\rightarrow 124 \\rightarrow 65 \\rightarrow 67$

- $|98 - 53| = 45$
- $|183 - 98| = 85$
- $|37 - 183| = 146$
- $|122 - 37| = 85$
- $|14 - 122| = 108$
- $|124 - 14| = 110$
- $|65 - 124| = 59$
- $|67 - 65| = 2$
- **Total Head Movement**: $45 + 85 + 146 + 85 + 108 + 110 + 59 + 2 = \\mathbf{640\\text{ cylinders}}$.

---

### 2. SSTF (Shortest Seek Time First)
Picks the pending request closest to the current head position.
Queue: $14, 37, 65, 67, 98, 122, 124, 183$. Initial head: $53$.

1. From 53: closest is **65** ($|65 - 53| = 12$)
2. From 65: closest is **67** ($|67 - 65| = 2$)
3. From 67: closest is **37** ($|37 - 67| = 30$) [vs 98 which is 31 away]
4. From 37: closest is **14** ($|14 - 37| = 23$)
5. From 14: closest is **98** ($|98 - 14| = 84$)
6. From 98: closest is **122** ($|122 - 98| = 24$)
7. From 122: closest is **124** ($|124 - 122| = 2$)
8. From 124: closest is **183** ($|183 - 124| = 59$)

- **Total Head Movement**: $12 + 2 + 30 + 23 + 84 + 24 + 2 + 59 = \\mathbf{236\\text{ cylinders}}$.
- *Drawback*: Can cause **starvation** of distant cylinders if requests keep arriving nearby.

---

### 3. SCAN (Elevator Algorithm)
Head moves in one direction servicing requests until it hits the **end of the disk (199)**, then reverses direction.
Head moves UP: $53 \\rightarrow 65 \\rightarrow 67 \\rightarrow 98 \\rightarrow 122 \\rightarrow 124 \\rightarrow 183 \\rightarrow \\mathbf{199} \\rightarrow 37 \\rightarrow 14$.

$$\\text{Total Movement} = (199 - 53) + (199 - 14) = 146 + 185 = \\mathbf{331\\text{ cylinders}}.$$

---

### 4. C-SCAN (Circular SCAN)
Moves in one direction to the end (199), immediately returns to the **opposite end (0)** without servicing requests on the return trip, then moves upwards.
Path: $53 \\rightarrow 65 \\rightarrow 67 \\rightarrow 98 \\rightarrow 122 \\rightarrow 124 \\rightarrow 183 \\rightarrow \\mathbf{199} \\rightarrow \\mathbf{0} \\rightarrow 14 \\rightarrow 37$.

$$\\text{Total Movement} = (199 - 53) + (199 - 0) + (37 - 0) = 146 + 199 + 37 = \\mathbf{382\\text{ cylinders}}.$$

---

### 5. LOOK
Like SCAN, but the head **only travels as far as the final request** in each direction (does NOT travel to the physical disk boundary 199).
Highest request is 183; lowest request is 14.
Path: $53 \\rightarrow 65 \\rightarrow 67 \\rightarrow 98 \\rightarrow 122 \\rightarrow 124 \\rightarrow 183 \\rightarrow 37 \\rightarrow 14$.

$$\\text{Total Movement} = (183 - 53) + (183 - 14) = 130 + 169 = \\mathbf{299\\text{ cylinders}}.$$

---

### 6. C-LOOK
Like C-SCAN, but only travels to the highest request (183), then wraps directly around to the lowest request (14) without servicing, and moves up to 37.
Path: $53 \\rightarrow 65 \\rightarrow 67 \\rightarrow 98 \\rightarrow 122 \\rightarrow 124 \\rightarrow 183 \\rightarrow 14 \\rightarrow 37$.

$$\\text{Total Movement} = (183 - 53) + (183 - 14) + (37 - 14) = 130 + 169 + 23 = \\mathbf{322\\text{ cylinders}}.$$

---

## D. Comparative Summary Table

| Algorithm | Total Head Movement | Starvation Risk? | Key Characteristics |
| :--- | :---: | :---: | :--- |
| **FCFS** | 640 | No | Simple, fair, highly erratic movement |
| **SSTF** | 236 | **Yes** | Low seek time, but starves distant cylinders |
| **SCAN** | 331 | No | Fairer distribution, visits physical boundary |
| **C-SCAN** | 382 | No | Uniform waiting time across all cylinders |
| **LOOK** | 299 | No | Practical elevator, reverses at last request |
| **C-LOOK** | 322 | No | Circular elevator, skips boundary travel |
""",

    "disk-reliability": """# Disk Reliability, Bad-Block Management & RAID Architectures

## A. Learning Objectives
- Understand secondary storage reliability challenges: sector failure, head crashes, and MTBF (Mean Time Between Failures).
- Explain **Bad-Block Management** and sector sparing techniques.
- Master all major **RAID Architectures**:
  - **RAID 0**: Striping (Performance only, zero redundancy)
  - **RAID 1**: Mirroring (High redundancy, 50% capacity overhead)
  - **RAID 4**: Block-level striping with dedicated parity disk
  - **RAID 5**: Block-level striping with distributed parity
  - **RAID 6**: Dual distributed parity (survives 2 simultaneous drive failures)
  - **RAID 10 (1+0)**: Striped mirrors (high throughput and enterprise fault tolerance)

## B. Bad Block Management
Disks with billions of sectors inevitably develop defective regions over time:
1. **Low-Level Formatting**: Disks are formatted at the factory with a list of initial defective sectors (P-list).
2. **Sector Sparing**: The disk controller reserves a pool of spare sectors on each cylinder. When bad sectors develop during usage, the controller remaps the bad sector to a spare sector (**Sector Forwarding**).

---

## C. RAID (Redundant Array of Independent Disks)

```mermaid
flowchart TD
    subgraph R0["RAID 0: Striping"]
        D0["Disk 0: Blocks 0, 2, 4"]
        D1["Disk 1: Blocks 1, 3, 5"]
    end
    subgraph R1["RAID 1: Mirroring"]
        M0["Disk 0: Data D"]
        M1["Disk 1: Copy D"]
    end
    subgraph R5["RAID 5: Distributed Parity"]
        P0["Disk 0: A1, B1, C_par"]
        P1["Disk 1: A2, B_par, C1"]
        P2["Disk 2: A_par, B2, C2"]
    end
```

### RAID Level Comparison Table

| Level | Technique | Redundancy Mechanism | Min Disks | Usable Capacity | Read Speed | Write Speed | Fault Tolerance |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **RAID 0** | Block striping | None | 2 | $N \\times S$ ($100\\%$) | High | High | **0 disk failures** |
| **RAID 1** | Mirroring | Duplicate copy | 2 | $1 \\times S$ ($50\\%$) | High | Normal | 1 disk failure |
| **RAID 4** | Striping + Dedicated Parity | Single Parity Disk ($P = D_1 \\oplus D_2$) | 3 | $(N-1) \\times S$ | High | Bottlenecked on Parity Disk | 1 disk failure |
| **RAID 5** | Striping + Distributed Parity | Distributed Parity ($P$ rotated) | 3 | $(N-1) \\times S$ | High | Good (no single bottleneck) | 1 disk failure |
| **RAID 6** | Dual distributed parity | $P + Q$ Parity codes | 4 | $(N-2) \\times S$ | High | Slower (two parities) | **2 disk failures** |
| **RAID 10** | Striped mirrors | RAID 1 mirrored pairs striped | 4 | $\\frac{N}{2} \\times S$ ($50\\%$) | Very High | High | Up to 1 disk per pair |

## D. Step-by-Step Solved Numerical Problem
> **Exam Problem**: An enterprise data center has four 2 TB hard disk drives ($N = 4$, $S = 2\\text{ TB}$). Calculate the usable capacity and fault tolerance if configured as (a) RAID 0, (b) RAID 1 (2 pairs), (c) RAID 5, and (d) RAID 6.

**Solution**:
- Total raw capacity = $4 \\times 2\\text{ TB} = 8\\text{ TB}$.
- **(a) RAID 0**:
  - Capacity: $4 \\times 2 = \\mathbf{8\\text{ TB}}$. Fault tolerance: 0 disk failure (loss of any drive corrupts all data).
- **(b) RAID 1 (RAID 10)**:
  - Capacity: $\\frac{4}{2} \\times 2 = \\mathbf{4\\text{ TB}}$ ($50\\%$ efficiency). Fault tolerance: 1 drive per mirror pair.
- **(c) RAID 5**:
  - Capacity: $(4 - 1) \\times 2 = \\mathbf{6\\text{ TB}}$ ($75\\%$ efficiency). Fault tolerance: Any 1 disk failure.
- **(d) RAID 6**:
  - Capacity: $(4 - 2) \\times 2 = \\mathbf{4\\text{ TB}}$ ($50\\%$ efficiency). Fault tolerance: Any 2 simultaneous disk failures.
"""
}

for topic_id, content in LESSONS.items():
    file_path = os.path.join(LESSONS_DIR, f"{topic_id}.md")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Generated Unit 3 lesson: {topic_id}.md ({len(content)} chars)")

print(f"Successfully generated all {len(LESSONS)} Unit 3 theoretical lessons.")
