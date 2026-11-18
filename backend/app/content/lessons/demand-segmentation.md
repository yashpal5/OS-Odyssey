# Demand Segmentation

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
1. CPU verifies logical offset $d < \text{Limit}$. If $d \ge \text{Limit}$, raise a segmentation violation trap.
2. Check valid bit in Segment Table Entry. If invalid:
   - Trap to OS: Segment Fault.
   - Allocate contiguous memory of size $\text{Limit}$ (using First Fit/Best Fit).
   - If no contiguous chunk is available, run compaction or segment replacement.
   - Load segment from secondary storage.
   - Set base address and valid bit to 1, then restart instruction.
