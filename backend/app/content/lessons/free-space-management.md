# Free-Space Management: Bitmaps, Linked Lists & Grouping

## A. Learning Objectives
- Formulate how the operating system tracks and reclaims unused disk blocks.
- Master the 4 major free-space management techniques:
  1. **Bit Vector / Bitmap**
  2. **Linked Free List**
  3. **Grouping (Index of Free Blocks)**
  4. **Counting**
- Calculate memory overhead for Bitmaps on modern multi-terabyte drives.

## B. Free-Space Tracking Techniques

```mermaid
flowchart TD
    subgraph Bitmap["1. Bit Vector / Bitmap"]
        B["1 1 0 0 1 1 0 1 0 0 1 ... (0 = Allocated, 1 = Free)"]
    end
    subgraph Link["2. Linked Free List"]
        L["Free Head -> Block 2 -> Block 6 -> Block 8 -> Nil"]
    end
    subgraph Group["3. Grouping"]
        G["Block 2 holds pointers to: [ Block 6, Block 8, Block 14, Block 29 ]"]
    end
    subgraph Count["4. Counting"]
        C["Contiguous runs: (Start: Block 12, Count: 4)"]
    end
```

### 1. Bit Vector (Bitmap)
- Each block is represented by a single bit:
  - `0` $\implies$ Block is allocated.
  - `1` $\implies$ Block is free.
- **Advantage**: Fast hardware search using CPU bit-scan instructions (`bsf`/`tzcnt`) to locate the first free bit or contiguous cluster.
- **Disadvantage**: Must be kept in main memory for speed; becomes large for massive storage volumes.

### 2. Linked Free List
- Links together all free disk blocks, keeping a pointer in kernel memory to the first free block.
- Each free block contains a pointer to the next free block.
- **Advantage**: Zero extra RAM overhead (stores pointers inside the free disk blocks themselves).
- **Disadvantage**: Traversing or searching the list requires reading blocks off disk, causing extreme I/O overhead.

### 3. Grouping
- Stores the addresses of $n$ free blocks in the first free block.
- The first $n-1$ addresses are actually free blocks; the $n$-th address points to another block containing the next $n$ free block addresses.
- Vastly faster than simple linked list because hundreds of free block pointers are loaded in one single disk read.

### 4. Counting
- Leverages the fact that several contiguous blocks are often allocated and freed simultaneously.
- Stores the address of the first free block and the number $n$ of contiguous free blocks that follow it (`(start_block, count)`).
- Highly compact for defragmented filesystems.

---

## C. Solved Numerical Problem: Bitmap Memory Overhead
> **Exam Problem**: Calculate the memory space required for a bitmap to manage a disk drive with capacity **2 TB**, where the disk block size is **4 KB**.

**Solution**:
1. Compute total blocks on the disk:
   $$\text{Total Blocks} = \frac{\text{Disk Capacity}}{\text{Block Size}} = \frac{2\text{ TB}}{4\text{ KB}} = \frac{2 \times 2^{40}\text{ bytes}}{4 \times 2^{10}\text{ bytes}} = \frac{2^{41}}{2^{12}} = 2^{29}\text{ blocks}$$
2. Since each block requires 1 bit:
   $$\text{Bitmap Size in Bits} = 2^{29}\text{ bits}$$
3. Convert to bytes:
   $$\text{Bitmap Size in Bytes} = \frac{2^{29}\text{ bits}}{8\text{ bits/byte}} = \frac{2^{29}}{2^3} = 2^{26}\text{ bytes}$$
4. Convert to megabytes:
   $$\text{Bitmap Size in MB} = \frac{2^{26}\text{ bytes}}{2^{20}\text{ bytes/MB}} = 2^6\text{ MB} = \mathbf{64\text{ MB}}$$
- *Conclusion*: A 64 MB bitmap in RAM is very manageable for a 2 TB disk!
