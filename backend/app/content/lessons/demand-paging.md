# Demand Paging & Effective Access Time (EAT)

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
- $p$: Page Fault Probability / Rate ($0 \le p \le 1$).
- $PFT$: Page Fault Service Time (typically 5 ms to 25 ms, encompassing disk seek, rotational latency, transfer, and context switch).

$$\text{EAT} = (1 - p) \times ma + p \times \text{Page Fault Service Time}$$

Where:
$$\text{Page Fault Service Time} = \text{Interrupt Overhead} + \text{Disk Read Time} + \text{Restart Overhead}$$

## E. Step-by-Step Solved Numerical Problems

### Problem 1: Standard EAT Calculation
> **Question**: Suppose physical memory access time is $ma = 100\text{ ns}$, and the average page fault service time is $PFT = 8\text{ ms} = 8,000,000\text{ ns}$. If 1 out of every 10,000 memory accesses causes a page fault, calculate the Effective Access Time (EAT) and the performance slowdown factor.

**Solution**:
1. Identify the given parameters:
   - $ma = 100\text{ ns}$
   - $PFT = 8,000,000\text{ ns}$
   - $p = \frac{1}{10,000} = 0.0001$
2. Apply the EAT formula:
   $$\text{EAT} = (1 - p) \times ma + p \times PFT$$
   $$\text{EAT} = (1 - 0.0001) \times 100 + 0.0001 \times 8,000,000$$
   $$\text{EAT} = 0.9999 \times 100 + 800$$
   $$\text{EAT} = 99.99 + 800 = 899.99\text{ ns} \approx 900\text{ ns}$$
3. Compute slowdown factor:
   $$\text{Slowdown} = \frac{\text{EAT}}{ma} = \frac{900\text{ ns}}{100\text{ ns}} = 9\times$$
   *A page fault rate of only 0.01% slows down memory access by 900%!*

---

### Problem 2: Maximum Acceptable Page Fault Rate for Target Degradation
> **Question**: If normal memory access time is $200\text{ ns}$ and page fault service time is $20\text{ ms} = 20,000,000\text{ ns}$, what is the maximum acceptable page fault rate $p$ to allow no more than a $10\%$ performance degradation?

**Solution**:
1. Maximum allowable $\text{EAT} = 200\text{ ns} + 10\% \times 200\text{ ns} = 220\text{ ns}$.
2. Set up equation:
   $$220 = (1 - p) \times 200 + p \times 20,000,000$$
   $$220 = 200 - 200p + 20,000,000p$$
   $$20 = p \times (20,000,000 - 200) \approx 20,000,000p$$
   $$p = \frac{20}{20,000,000} = 10^{-6} = 0.000001$$
3. **Conclusion**: To keep performance loss under 10%, fewer than **1 in every 1,000,000 accesses** can trigger a page fault!

## F. Exam Preparation & Review Questions
1. *Why must the CPU support instruction restart for demand paging to work?*
   - If an instruction faults midway through execution (e.g., an MVC block copy that faults across page boundaries), the CPU must be able to restore registers and program counter to the state before the instruction started.
2. *State the components of Page Fault Service Time.*
   - Servicing page fault trap, context switch to OS pager, searching for page on disk, read disk block into frame via DMA, wait in I/O queue, disk read interrupt handling, updating PTE, and context switch back to user process.
