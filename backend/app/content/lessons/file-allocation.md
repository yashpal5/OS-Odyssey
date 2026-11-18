# File Allocation Methods: Contiguous, Linked & Indexed

## A. Learning Objectives
- Master the three classical file block allocation strategies:
  1. **Contiguous Allocation**
  2. **Linked Allocation (and File Allocation Table - FAT)**
  3. **Indexed Allocation (and UNIX Inode Multilevel Pointers)**
- Compare access speed (sequential vs direct), storage overhead, and external fragmentation across all three methods.
- Calculate file capacity and address translation for **UNIX Inode multilevel structures**.

## B. Allocation Mechanisms Overview

```mermaid
flowchart TD
    subgraph Contig["1. Contiguous Allocation"]
        C_Dir["Dir: 'fileA' | Start: 0 | Len: 4"]
        C_Blocks["Blocks: [ 0 ]-[ 1 ]-[ 2 ]-[ 3 ] (Contiguous)"]
    end

    subgraph Linked["2. Linked Allocation"]
        L_Dir["Dir: 'fileB' | Start: 8 | End: 19"]
        L_Blocks["Block 8 -> Block 12 -> Block 3 -> Block 19 -> Nil"]
    end

    subgraph Indexed["3. Indexed Allocation"]
        I_Dir["Dir: 'fileC' | Index Block: 24"]
        I_Block["Block 24: [ 4, 17, 89, 102 ]"]
    end
```

---

## C. In-Depth Allocation Methods Comparison

### 1. Contiguous Allocation
- Each file occupies a set of consecutive physical blocks on the disk.
- **Advantages**: Outstanding sequential and direct access performance (minimal disk head seek).
- **Disadvantages**:
  - Severe **External Fragmentation** (variable sized holes develop over time, requiring compaction).
  - Pre-allocation dilemma: Must know maximum file size in advance. If file grows beyond contiguous space, it must be relocated.

### 2. Linked Allocation
- Each file is a linked list of disk blocks. Each block contains a data payload and a pointer to the next block.
- **Advantages**: Zero external fragmentation; files can grow arbitrarily as long as any free blocks exist.
- **Disadvantages**:
  - **No Direct Access**: Finding block $k$ requires traversing $k-1$ disk reads ($O(N)$ seek overhead).
  - Pointer overhead wastes bytes within each block (e.g., 4 bytes out of 512).
  - Reliability hazard: A single corrupted pointer loses the entire remainder of the file.
- **FAT (File Allocation Table)**: Microsoft FAT moves all pointers out of data blocks into a centralized table in RAM, enabling direct access while retaining linked allocation.

### 3. Indexed Allocation
- Brings all block pointers together into an **Index Block** allocated for each file.
- **Advantages**: Supports fast direct random access without external fragmentation.
- **Disadvantages**: Small files suffer pointer overhead (an entire 4 KB block used for index even for a 1 KB file). Very large files exceed a single index block, requiring multilevel index schemes.

---

## D. Comprehensive Solved Problem: UNIX Inode Pointer Calculation
> **Classical University Exam Problem**:
> A UNIX file system uses an Inode with:
> - **12 Direct block pointers**
> - **1 Singly Indirect pointer**
> - **1 Doubly Indirect pointer**
> - **1 Triply Indirect pointer**
> Assume disk block size = **4 KB (4,096 bytes)** and each block pointer is **4 bytes**.
> Calculate:
> 1. Pointers per indirect block.
> 2. Maximum file size addressable by this inode.

```mermaid
flowchart TD
    Inode["UNIX Inode"] --> D0["12 Direct Pointers -> 12 Data Blocks"]
    Inode --> S1["1 Single Indirect -> 1 Block of Pointers -> 1024 Data Blocks"]
    Inode --> D2["1 Double Indirect -> 1024 Pointers -> 1024 Blocks -> 1,048,576 Blocks"]
    Inode --> T3["1 Triple Indirect -> 1024 x 1024 x 1024 Data Blocks"]
```

**Step-by-Step Solution**:
1. **Pointers per Block**:
   $$\text{Pointers per Block} = \frac{\text{Block Size}}{\text{Pointer Size}} = \frac{4,096\text{ bytes}}{4\text{ bytes}} = 1,024\text{ pointers} = 2^{10}$$

2. **Capacity Breakdown**:
   - **Direct Blocks**:
     $$12 \times 4\text{ KB} = 48\text{ KB}$$
   - **Single Indirect**:
     $$1,024 \times 4\text{ KB} = 4,096\text{ KB} = 4\text{ MB}$$
   - **Double Indirect**:
     $$1,024 \times 1,024 \times 4\text{ KB} = 1,048,576 \times 4\text{ KB} = 4,194,304\text{ KB} = 4\text{ GB}$$
   - **Triple Indirect**:
     $$1,024 \times 1,024 \times 1,024 \times 4\text{ KB} = 1,073,741,824 \times 4\text{ KB} = 4,194,304\text{ MB} = 4\text{ TB}$$

3. **Maximum File Size**:
   $$\text{Total Max Size} = 48\text{ KB} + 4\text{ MB} + 4\text{ GB} + 4\text{ TB} \approx \mathbf{4.004\text{ TB}}$$
