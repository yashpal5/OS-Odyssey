# Disk Reliability, Bad-Block Management & RAID Architectures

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
| **RAID 0** | Block striping | None | 2 | $N \times S$ ($100\%$) | High | High | **0 disk failures** |
| **RAID 1** | Mirroring | Duplicate copy | 2 | $1 \times S$ ($50\%$) | High | Normal | 1 disk failure |
| **RAID 4** | Striping + Dedicated Parity | Single Parity Disk ($P = D_1 \oplus D_2$) | 3 | $(N-1) \times S$ | High | Bottlenecked on Parity Disk | 1 disk failure |
| **RAID 5** | Striping + Distributed Parity | Distributed Parity ($P$ rotated) | 3 | $(N-1) \times S$ | High | Good (no single bottleneck) | 1 disk failure |
| **RAID 6** | Dual distributed parity | $P + Q$ Parity codes | 4 | $(N-2) \times S$ | High | Slower (two parities) | **2 disk failures** |
| **RAID 10** | Striped mirrors | RAID 1 mirrored pairs striped | 4 | $\frac{N}{2} \times S$ ($50\%$) | Very High | High | Up to 1 disk per pair |

## D. Step-by-Step Solved Numerical Problem
> **Exam Problem**: An enterprise data center has four 2 TB hard disk drives ($N = 4$, $S = 2\text{ TB}$). Calculate the usable capacity and fault tolerance if configured as (a) RAID 0, (b) RAID 1 (2 pairs), (c) RAID 5, and (d) RAID 6.

**Solution**:
- Total raw capacity = $4 \times 2\text{ TB} = 8\text{ TB}$.
- **(a) RAID 0**:
  - Capacity: $4 \times 2 = \mathbf{8\text{ TB}}$. Fault tolerance: 0 disk failure (loss of any drive corrupts all data).
- **(b) RAID 1 (RAID 10)**:
  - Capacity: $\frac{4}{2} \times 2 = \mathbf{4\text{ TB}}$ ($50\%$ efficiency). Fault tolerance: 1 drive per mirror pair.
- **(c) RAID 5**:
  - Capacity: $(4 - 1) \times 2 = \mathbf{6\text{ TB}}$ ($75\%$ efficiency). Fault tolerance: Any 1 disk failure.
- **(d) RAID 6**:
  - Capacity: $(4 - 2) \times 2 = \mathbf{4\text{ TB}}$ ($50\%$ efficiency). Fault tolerance: Any 2 simultaneous disk failures.
