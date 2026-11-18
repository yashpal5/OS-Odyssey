# Segmentation

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand Segmentation as a memory management scheme that aligns with the programmer's view of a program.
- Map logical addresses $\langle s, d \rangle$ through a Segment Table (Base and Limit).
- Contrast Paging and Segmentation across transparency, fragmentation, and protection.

## B. Concepts & Translation
A program is a collection of logical segments: main program, procedures, functions, global variables, stack, and heap.
- **Logical Address**: $\langle \text{segment-number } s, \text{offset } d \rangle$.
- **Segment Table**:
  - **Base**: Starting physical memory address of the segment.
  - **Limit**: Exact length of the segment.

```mermaid
flowchart LR
    CPU["CPU <s, d>"] --> Check{"d < Limit?"}
    Check -- Yes --> Add["Physical Address = Base + d"]
    Check -- No --> Trap["TRAP: Addressing Error\n(Segmentation Fault)"]
    Add --> RAM["Physical Memory"]
    style Check fill:#FFFBEB,stroke:#F59E0B
    style Trap fill:#FEE2E2,stroke:#EF4444
    style RAM fill:#ECFDF5,stroke:#10B981
```

## C. Comparison: Paging vs Segmentation

| Feature | Paging | Segmentation |
|---|---|---|
| **Programmer View** | Invisible / Transparent to programmer | Reflects programmer's modular view |
| **Block Size** | Fixed size (e.g., 4 KB) | Variable size (determined by segment length) |
| **Address Structure** | Single integer divided by hardware into $p$ and $d$ | Two-dimensional address $\langle s, d \rangle$ |
| **Fragmentation** | Suffers from internal fragmentation; no external | Suffers from external fragmentation; no internal |
| **Protection & Sharing**| Difficult to protect logical units cleanly | Natural: entire code procedure or array shared |
