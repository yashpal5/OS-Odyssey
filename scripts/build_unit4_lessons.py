"""
Build complete classroom-depth lessons for Unit 4:
1. file-concepts
2. access-methods
3. directory-structures
4. filesystem-structure
5. file-allocation
6. free-space-management
7. protection
8. authentication
9. program-threats
10. system-threats
11. intrusion-detection
"""
import os
import sys

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

LESSONS_DIR = os.path.join("backend", "app", "content", "lessons")
os.makedirs(LESSONS_DIR, exist_ok=True)

LESSONS = {
    "file-concepts": """# File Concept, Attributes & Operations

## A. Learning Objectives
- Define what a **File** is from the operating system perspective: a contiguous logical address space abstracting physical storage media.
- Examine file naming, file types (regular files, directories, special character/block devices, FIFO pipes, sockets), and internal file structures (byte stream vs record sequence).
- Identify and understand universal **File Attributes**: Name, Identifier, Type, Location, Size, Protection, and Timestamps.
- Trace the lifecycle of primitive **File Operations**: `create`, `open`, `read`, `write`, `seek`, `truncate`, `close`, and `delete`.
- Contrast the **System-Wide Open-File Table** with the **Per-Process Open-File Table** and file descriptors.

## B. Formal Definition & Motivation
> **File**: A named collection of related information recorded on secondary storage, presented to user processes as a uniform, contiguous logical address space.

Secondary storage devices (magnetic disks, NVMe SSDs, optical drives) deal in physical sectors and flash blocks. The operating system abstracts these low-level hardware structures into files, freeing applications from hardware-specific physical geometries.

## C. File Attributes
The metadata describing a file is stored in a special data structure called the **File Control Block (FCB)** (or **inode** in UNIX/Linux systems):
1. **Name**: Human-readable string identifier (e.g., `os_lab_report.pdf`).
2. **Identifier**: Unique internal system number (e.g., inode number `142857`) that uniquely references the file within the file system.
3. **Type**: Distinguishes file format for systems supporting multiple types (e.g., `.c`, `.txt`, `.tar`, `.exe`).
4. **Location**: Pointers to the physical disk blocks or clusters where file data actually resides.
5. **Size**: Current file length in bytes and the total number of blocks allocated.
6. **Protection**: Access control permissions specifying who can read, write, or execute the file (`rwxr-xr--`).
7. **Timestamps & User Identification**: Creation time, last modification time, last access time, and owner user ID (UID) / group ID (GID).

```mermaid
flowchart TD
    subgraph FCB["File Control Block (FCB) / inode"]
        F1["File Identifier: 29481"]
        F2["Permissions: -rw-r--r-- (0644)"]
        F3["Owner: UID=1001, GID=1001"]
        F4["Size: 42,108 Bytes"]
        F5["Timestamps: Access, Modify, Change"]
        F6["Data Block Pointers: Direct & Indirect"]
    end
```

---

## D. File Operations & The Open-File Architecture
Opening a file repeatedly without caching metadata would require traversing directory trees on disk for every `read()` and `write()`, causing crippling I/O latency. Modern operating systems employ a two-tiered open-file table:

```mermaid
flowchart LR
    subgraph Process["Process Virtual Space"]
        FD["File Descriptor 3<br/>(Index into Per-Process Table)"]
    end

    subgraph PerProc["Per-Process Open-File Table"]
        P1["Entry 3:<br/>- Current File Offset<br/>- Access Mode (O_RDWR)<br/>- Ptr to Sys Table"]
    end

    subgraph SysProc["System-Wide Open-File Table"]
        S1["Entry for 'data.bin':<br/>- Open Count = 2<br/>- File Lock Status<br/>- Ptr to Inode in RAM"]
    end

    subgraph InodeRAM["In-Memory Inode Table"]
        I1["Cached Inode 29481<br/>- Disk block pointers"]
    end

    Process --> PerProc
    PerProc --> SysProc
    SysProc --> InodeRAM
```

### Steps during `open()`:
1. Search directory structure for the target file name.
2. Verify access permissions.
3. Allocate an entry in the **System-Wide Open-File Table** (or increment its `Open Count` if another process already has it open).
4. Create an entry in the **Per-Process Open-File Table** pointing to the system-wide entry and initialize the current byte offset to `0`.
5. Return the small integer index (**file descriptor**) to user space.

### Steps during `read()`:
1. Use file descriptor to look up current offset in per-process table.
2. Read bytes from disk blocks referenced via in-memory inode.
3. Advance per-process file offset pointer by the number of bytes read.

---

## E. Real-Life Analogy
> **Office File Cabinet Analogy**:
> A file in a filing cabinet has a label on the tab (file name), a barcode (file identifier), and a log on the front cover noting who checked it out and when (timestamps and permissions).
> When you want to inspect documents inside, you don't keep walking to the filing cabinet for every single sentence. You "open" the folder, place it on your active desk (per-process table), use a bookmark (file offset pointer) to keep track of where you are reading, and finally "close" and return it to the cabinet when finished.

## F. Exam Preparation Checklist
- [x] Distinguish between per-process and system-wide open-file tables.
- [x] Explain what happens when multiple processes open the same file concurrently (shared system-wide entry, independent file offset pointers).
- [x] List 6 common file operations and their system call equivalents (`open`, `read`, `write`, `lseek`, `close`, `unlink`).
""",

    "access-methods": """# File Access Methods: Sequential, Direct & Indexed

## A. Learning Objectives
- Compare and contrast the three fundamental file access mechanisms:
  1. **Sequential Access**
  2. **Direct / Relative Access (Random Access)**
  3. **Indexed Access**
- Analyze appropriate workload characteristics for each access method.
- Understand how file access methods map onto physical media (magnetic tapes vs magnetic disks / SSDs).

## B. The Three Primary Access Methods

```mermaid
flowchart TD
    AM["File Access Methods"] --> Seq["1. Sequential Access<br/>Information processed in order, byte-by-byte"]
    AM --> Dir["2. Direct Access (Random)<br/>Instant jump to any block using block number"]
    AM --> Idx["3. Indexed Access<br/>Key-based lookup using separate index table"]
```

### 1. Sequential Access
- **Mechanism**: The simplest and most ubiquitous access method. Information in the file is processed strictly in order, one record/byte after another.
- **Operations**:
  - `read_next()`: Reads the next portion of the file and automatically advances the internal pointer.
  - `write_next()`: Appends to the end of the file and advances the pointer.
  - `reset()`: Rewinds the pointer back to the beginning of the file.
- **Physical Media Suitability**: Perfect for magnetic tape drives, audio/video streams, log files, and compilers reading source code.

### 2. Direct Access (Random / Relative Access)
- **Mechanism**: The file is viewed as a numbered sequence of fixed-size blocks or records ($0, 1, 2, \\dots, N$). A program can read or write any block immediately in arbitrary order.
- **Operations**:
  - `read(n)`: Reads block number $n$.
  - `write(n)`: Writes block number $n$.
  - `lseek(n)`: Positions the file pointer directly at byte or block offset $n$.
- **Suitability**: Essential for relational databases, file systems, disk images, and virtual machines where random access to disk blocks is continuous.

### 3. Indexed Access
- **Mechanism**: An index is constructed on top of the base file, much like the index at the back of a textbook.
  - The index contains a search key and a direct pointer to the target block.
  - To find an item, the OS performs a fast binary search or B-tree traversal on the index, retrieves the block pointer, and directly fetches that single block.
- **Suitability**: Large relational database tables, airline reservation systems, and indexed sequential files (ISAM).

---

## C. Comprehensive Comparison Table

| Attribute | Sequential Access | Direct (Random) Access | Indexed Access |
| :--- | :--- | :--- | :--- |
| **Pointer Movement** | Monotonic increment (`offset++`) | Arbitrary jump (`seek(n)`) | Key lookup $\\rightarrow$ pointer jump |
| **Search Time** | $O(N)$ linear scan | $O(1)$ if block number is known | $O(\\log K) + O(1)$ |
| **Hardware Requirement** | Sequential tape or disk | Random-access disk / NVMe SSD | Random-access disk / NVMe SSD |
| **Storage Overhead** | Zero extra overhead | Minor (block alignment) | Index structure space overhead |
| **Primary Example** | Compilers, audio streaming, `.log` files | Relational DB engine, VM virtual disk (`.qcow2`) | Banking account lookup by Account ID |

## D. Exam Review Question
*How can direct access be simulated on a sequential access medium?*
- By reading and discarding all intervening records until the desired block is reached ($O(N)$ sequential skip), which is extremely slow on tape media.
""",

    "directory-structures": """# Directory Structures & Path Traversal

## A. Learning Objectives
- Formulate the directory as a symbol table translating human-readable file names into File Control Block (FCB/inode) pointers.
- Trace the historical evolution of directory structures:
  1. **Single-Level Directory**
  2. **Two-Level Directory**
  3. **Tree-Structured Directory**
  4. **Acyclic-Graph Directory**
  5. **General Graph Directory (Cycles & Garbage Collection)**
- Master the difference between **Hard Links** and **Symbolic (Soft) Links**.
- Distinguish between **Absolute Paths** and **Relative Paths**.

## B. Directory Structure Models

```mermaid
flowchart TD
    subgraph Single["1. Single-Level: All files in 1 folder (Name collision problem)"]
        S_Root["Single Directory"] --> F1["cat.c"]
        S_Root --> F2["data.txt"]
        S_Root --> F3["test.py"]
    end

    subgraph Two["2. Two-Level: Root -> User Master Dir -> User Files"]
        T_Root["Root"] --> U1["User Alice"]
        T_Root --> U2["User Bob"]
        U1 --> UF1["lab.c"]
        U2 --> UF2["lab.c (No Collision!)"]
    end

    subgraph Tree["3. Tree-Structured: Arbitrary nested subdirectories"]
        TR_Root["/ (Root)"] --> TR_Home["/home"]
        TR_Root --> TR_Etc["/etc"]
        TR_Home --> TR_Alice["/home/alice"]
        TR_Alice --> TR_Lab["/home/alice/os_lab"]
    end
```

### 1. Single-Level Directory
- Single common list containing all files in the system.
- **Fatal Flaw**: Name collisions occur whenever multiple users want to name a file `prog.c` or `notes.txt`. No privacy or organizational hierarchy.

### 2. Two-Level Directory
- Master Directory contains an entry for each user; each user has their own private User File Directory (UFD).
- Eliminates cross-user name collisions, but isolates users and prevents hierarchical organization.

### 3. Tree-Structured Directory
- Modern standard (UNIX, Windows, macOS).
- A root directory can contain files and subdirectories of arbitrary depth.
- **Path Names**:
  - **Absolute Path**: Begins at the root (`/home/student/os/lab1.c` or `C:\\Users\\Student\\`).
  - **Relative Path**: Begins at the Current Working Directory (`CWD`) (e.g., `./lab1.c` or `../data/input.txt`).

---

## C. Acyclic-Graph vs General Graph Directories

```mermaid
flowchart TD
    subgraph Acyclic["Acyclic Graph Directory (Shared Files via Links)"]
        D1["/project_alpha"] --> Shared["shared_code.c"]
        D2["/project_beta"] --> Shared
    end

    subgraph Cyclic["General Graph with Cycle (Garbage Collection Hazard)"]
        CD1["Dir A"] --> CD2["Dir B"]
        CD2 --> CD3["Dir C"]
        CD3 -->|Back link| CD1
    end
```

1. **Acyclic-Graph Directory**:
   - Allows subdirectories or files to be shared between multiple parent directories.
   - **Hard Link**: Another directory entry directly points to the exact same inode. The inode maintains a **Reference Count**. When a hard link is unlinked, the count is decremented; disk blocks are freed only when reference count reaches `0`.
   - **Symbolic Link (Soft Link)**: A special file whose data content is simply the string pathname of another target file. If the original file is deleted, the symlink becomes a **dangling pointer**.
2. **General Graph Directory**:
   - If directories can link to other directories, cycles can form.
   - **Problem**: Reference counting fails on cycles because self-referencing loops never reach `0` reference count even when disconnected from root!
   - **Solution**: Prohibit directory hard links (as in Linux/UNIX) or run an expensive Mark-and-Sweep garbage collection algorithm.

## D. Hard Link vs Soft Link Comparison Table

| Property | Hard Link | Symbolic (Soft) Link |
| :--- | :--- | :--- |
| **Inode Relationship** | Shares the exact same inode number | Allocates a brand new, independent inode |
| **File System Boundaries** | Cannot cross file system / partition boundaries | Can span across different drives and network mounts |
| **Directories** | Generally disallowed for directories to prevent cycles | Allowed for directories |
| **Target Deletion** | Target data remains accessible until link count reaches 0 | Link breaks, leaving a "dangling link" error |
| **Storage Cost** | Zero extra data blocks | Consumes a small data block to store path string |
""",

    "filesystem-structure": """# File-System Structure, Implementation & Virtual File System (VFS)

## A. Learning Objectives
- Formulate the layered architecture of an operating system file-system subsystem from application calls to physical storage.
- Dissect on-disk file system data structures: Boot Control Block, Superblock (Volume Control Block), Inodes, and Directory blocks.
- Trace in-memory file system structures: In-memory Mount Table, Directory Cache, and Inode Cache.
- Master the role of the **Virtual File System (VFS)** layer in unifying heterogeneous file systems (ext4, NTFS, FAT32, NFS) under POSIX system call semantics.

## B. Layered File System Architecture

```mermaid
flowchart TD
    App["Application Programs (printf, fopen, open, read)"] --> LogicalFS["1. Logical File System<br/>(Manages metadata, inodes, directory traversal, protection)"]
    LogicalFS --> FileOrg["2. File-Organization Module<br/>(Translates logical block # to physical sector LBA)"]
    FileOrg --> BasicFS["3. Basic File System<br/>(Issues generic block read/write commands to drivers)"]
    BasicFS --> IOControl["4. I/O Control (Device Drivers & Interrupt Handlers)<br/>(Translates commands into device-specific controller registers)"]
    IOControl --> Hardware["5. Physical Storage Devices (NVMe, SATA HDD, USB Flash)"]
```

---

## C. On-Disk and In-Memory Data Structures

### 1. On-Disk Structures:
- **Boot Control Block (Boot Block / MBR / UEFI ESP)**: Contains the bootstrap code to load the OS kernel into memory.
- **Superblock (Volume Control Block)**: Contains filesystem master metadata: total block count, free block count, block size, inode table start address, and magic number.
- **Inode Table**: An array of File Control Blocks on disk.
- **Data Blocks**: The physical blocks containing actual user file contents and directory listings.

### 2. In-Memory Structures:
- **Mount Table**: Tracks all mounted file systems and their mount points.
- **Directory-Structure Cache (dentry cache)**: Speeds up path resolution by caching recent directory lookups.
- **System-Wide Open-File Table & Inode Cache**: In-memory copies of active FCBs.

---

## D. The Virtual File System (VFS) Abstraction
How does a single Linux OS allow a user program to copy a file from an ext4 SSD to a FAT32 USB drive or a remote NFS server using standard `read()` and `write()` calls?

```mermaid
flowchart TD
    User["User Application"] --> SysCall["POSIX System Call Interface (open, read, write, close)"]
    SysCall --> VFS["Virtual File System (VFS) Interface<br/>(struct inode_operations, struct file_operations)"]
    VFS --> ext4["ext4 File System Driver"]
    VFS --> fat32["FAT32 File System Driver"]
    VFS --> nfs["NFS Network Client Driver"]
    ext4 --> LocalDisk["Local SSD"]
    fat32 --> USB["USB Flash Drive"]
    nfs --> Net["Remote Linux File Server"]
```

The **VFS** provides an object-oriented interface inside the C kernel defining standard operations:
- `vfs_read()`
- `vfs_write()`
- `vfs_open()`
Each specific file system implementation provides a table of function pointers implementing these methods for its specific on-disk format.

## E. Journaling File Systems
Traditional file systems (like old ext2) were susceptible to metadata corruption if power was cut mid-write.
- **Journaling (ext4, NTFS, XFS)**: Maintains a circular log (journal).
- Before modifying metadata on disk, the intended changes are written sequentially to the journal (**Write-Ahead Logging**).
- After disk commit, the journal entry is marked completed.
- Upon reboot after a crash, the OS replays uncommitted journal transactions in seconds, eliminating slow `fsck` full disk scans.
""",

    "file-allocation": """# File Allocation Methods: Contiguous, Linked & Indexed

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
   $$\\text{Pointers per Block} = \\frac{\\text{Block Size}}{\\text{Pointer Size}} = \\frac{4,096\\text{ bytes}}{4\\text{ bytes}} = 1,024\\text{ pointers} = 2^{10}$$

2. **Capacity Breakdown**:
   - **Direct Blocks**:
     $$12 \\times 4\\text{ KB} = 48\\text{ KB}$$
   - **Single Indirect**:
     $$1,024 \\times 4\\text{ KB} = 4,096\\text{ KB} = 4\\text{ MB}$$
   - **Double Indirect**:
     $$1,024 \\times 1,024 \\times 4\\text{ KB} = 1,048,576 \\times 4\\text{ KB} = 4,194,304\\text{ KB} = 4\\text{ GB}$$
   - **Triple Indirect**:
     $$1,024 \\times 1,024 \\times 1,024 \\times 4\\text{ KB} = 1,073,741,824 \\times 4\\text{ KB} = 4,194,304\\text{ MB} = 4\\text{ TB}$$

3. **Maximum File Size**:
   $$\\text{Total Max Size} = 48\\text{ KB} + 4\\text{ MB} + 4\\text{ GB} + 4\\text{ TB} \\approx \\mathbf{4.004\\text{ TB}}$$
""",

    "free-space-management": """# Free-Space Management: Bitmaps, Linked Lists & Grouping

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
  - `0` $\\implies$ Block is allocated.
  - `1` $\\implies$ Block is free.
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
   $$\\text{Total Blocks} = \\frac{\\text{Disk Capacity}}{\\text{Block Size}} = \\frac{2\\text{ TB}}{4\\text{ KB}} = \\frac{2 \\times 2^{40}\\text{ bytes}}{4 \\times 2^{10}\\text{ bytes}} = \\frac{2^{41}}{2^{12}} = 2^{29}\\text{ blocks}$$
2. Since each block requires 1 bit:
   $$\\text{Bitmap Size in Bits} = 2^{29}\\text{ bits}$$
3. Convert to bytes:
   $$\\text{Bitmap Size in Bytes} = \\frac{2^{29}\\text{ bits}}{8\\text{ bits/byte}} = \\frac{2^{29}}{2^3} = 2^{26}\\text{ bytes}$$
4. Convert to megabytes:
   $$\\text{Bitmap Size in MB} = \\frac{2^{26}\\text{ bytes}}{2^{20}\\text{ bytes/MB}} = 2^6\\text{ MB} = \\mathbf{64\\text{ MB}}$$
- *Conclusion*: A 64 MB bitmap in RAM is very manageable for a 2 TB disk!
""",

    "protection": """# Protection, Access Matrix & Principle of Least Privilege

## A. Learning Objectives
- Distinguish between **Security** (defense against external attackers and intrusion) and **Protection** (internal mechanism controlling resource access by programs and users).
- Understand the **Principle of Least Privilege (PoLP)**.
- Formulate the **Access Matrix** model with Domains (Subjects), Objects, and Rights.
- Contrast the two real-world implementations of the Access Matrix:
  1. **Access Control Lists (ACLs)** (Object-centric)
  2. **Capability Lists (C-Lists)** (Domain-centric)

## B. Formal Definitions & Core Concepts
> **Protection**: A mechanism inside an operating system for controlling the access of programs, processes, or users to the resources defined by a computer system.

> **Principle of Least Privilege**: Programs, users, and systems should be granted only the minimum necessary privileges required to perform their designated tasks, for the shortest duration necessary.

## C. The Access Matrix Model

```mermaid
flowchart TD
    subgraph AM["Access Matrix Model"]
        Row["Domains (Rows): Users / Processes"]
        Col["Objects (Columns): Files, Devices, Memory Regions"]
        Cell["Matrix Entry: [Read, Write, Execute, Delete]"]
    end
```

| Domain / Subject | File 1 (`lab.c`) | File 2 (`grades.db`) | Printer 1 |
| :--- | :--- | :--- | :--- |
| **Domain 1 (Student)** | Read, Write | --- | Print |
| **Domain 2 (Professor)**| Read, Write, Execute | Read, Write | Print |
| **Domain 3 (Auditor)** | Read | Read | --- |

---

## D. Real-World Implementations: ACL vs Capability Lists
The full Access Matrix is vast and extremely sparse (99.9% of entries are empty). Storing it as a dense 2D array is completely impractical. Systems decompose it in one of two ways:

```mermaid
flowchart LR
    subgraph ACL["Access Control List (By Column / Object)"]
        FileObj["File: 'grades.db'"] --> ACL_List["ACL:<br/>- Student: None<br/>- Professor: Read, Write<br/>- Auditor: Read"]
    end

    subgraph CapList["Capability List (By Row / Subject)"]
        UserDomain["Domain: Professor"] --> Cap_List["Capability Ticket Ring:<br/>- [File 1: R/W/X]<br/>- [File 2: R/W]<br/>- [Printer 1: Print]"]
    end
```

### 1. Access Control Lists (ACLs - Decomposing by Column)
- Attached directly to each **Object**.
- When Domain $D$ attempts operation $O$ on Object $X$, the OS checks $X$'s ACL to see if $D$ is permitted.
- **Example**: UNIX permissions (`chmod 755 file`), Windows NTFS ACLs.
- **Advantage**: Easy to revoke permissions for a specific file or check who can access a given object.
- **Disadvantage**: Difficult to determine all objects accessible by a specific user.

### 2. Capability Lists (Decomposing by Row)
- Attached to each **Domain / Subject** as an unforgeable hardware or OS token/ticket.
- Possessing the capability grants immediate access to the object.
- **Advantage**: Fast localized checks; naturally supports fine-grained privilege delegation.
- **Disadvantage**: **Revocation is extremely difficult** (like trying to recall physical concert tickets once distributed).
""",

    "authentication": """# User Authentication & Password Hashing

## A. Learning Objectives
- Formulate the role of User Authentication in binding an active process to a verified human identity.
- Analyze the 4 fundamental authentication factors:
  1. **Knowledge Factor**: Something you know (Passwords, Passphrases, PINs)
  2. **Possession Factor**: Something you have (Smartcards, Hardware OTP Fobs, SMS/Authenticator Apps)
  3. **Inherence Factor**: Something you are (Biometrics: Fingerprint, Retina, Facial recognition)
  4. **Context Factor**: Where you are (IP subnet, GPS geolocation, device posture)
- Master cryptographic password storage: **Cryptographic Hashes (SHA-256, Argon2, bcrypt)**, **Salting**, and defense against Rainbow Table attacks.

## B. Cryptographic Password Storage & Salting

```mermaid
flowchart TD
    subgraph Registration["1. User Registration"]
        Pass["User Plaintext Password: 'Secret123'"] --> SaltGen["Generate Cryptographically Secure Random Salt: 'x9#k2!Lq'"]
        Pass & SaltGen --> HashFunc["Slow Cryptographic Hash (Argon2id / bcrypt)"]
        HashFunc --> Digest["Hash Digest: '$argon2id$v=19$...$'"]
        Digest & SaltGen --> DB["Store [Username, Salt, Hash] in Database (NEVER PLAINTEXT!)"]
    end

    subgraph Verification["2. Login Verification"]
        InputPass["Login Attempt: 'Secret123'"] --> FetchSalt["Fetch stored Salt from DB"]
        InputPass & FetchSalt --> ReHash["Run identical Hash Function"]
        ReHash --> Compare{"Recomputed Hash == Stored Hash?"}
        Compare -- Yes --> Grant["AUTHENTICATED"]
        Compare -- No --> Deny["REJECT ACCESS"]
    end
```

### Why Salting is Crucial:
1. **Identical Passwords Produce Different Hashes**: If Alice and Bob both choose `password123`, unique random salts ensure their database hashes look completely different.
2. **Defeats Precomputed Rainbow Tables**: Attackers cannot look up precomputed hash tables because the salt must be included in the hash calculation.
3. **Key Stretching**: Modern algorithms (Argon2, bcrypt, scrypt) deliberately consume CPU iterations and memory to make offline brute-force attacks computationally infeasible.

## C. Multi-Factor Authentication (MFA)
- True MFA requires credentials from **two or more distinct factors** (e.g., Password [Knowledge] + TOTP Authenticator Code [Possession]).
- Presenting two things from the same factor (e.g., password + mother's maiden name) is **not** MFA; it is simply two knowledge-based checks.
""",

    "program-threats": """# Program Threats: Viruses, Worms, Trojans & Buffer Overflows

## A. Learning Objectives
- Classify major software security threats: Trojan Horses, Trap Doors (Backdoors), Logic Bombs, Viruses, and Worms.
- Formulate the precise architectural anatomy of a **Stack Buffer Overflow** attack.
- Understand modern OS mitigations: **Stack Canaries**, **Address Space Layout Randomization (ASLR)**, and **Non-Executable Stacks ($W \\oplus X$)**.

## B. Classification of Program Threats

```mermaid
flowchart TD
    Threats["Program Security Threats"] --> Trojan["Trojan Horse<br/>Disguised as useful tool, carries malicious payload"]
    Threats --> Trap["Trap Door / Backdoor<br/>Undocumented bypass left by developer"]
    Threats --> Logic["Logic Bomb<br/>Executes malicious action when condition is met"]
    Threats --> Buffer["Stack Buffer Overflow<br/>Overwrites return address on call stack"]
    Threats --> Virus["Computer Virus<br/>Self-replicating code attached to host files"]
```

---

## C. Deep Dive: Stack Buffer Overflow Anatomy
In C and C++, functions that do not perform strict array bounds checking (such as `strcpy()`, `gets()`, `sprintf()`) are vulnerable to buffer overflows.

```mermaid
flowchart TD
    subgraph NormalStack["Normal Stack Frame"]
        Local["Local Array Buffer: char buf[64]"]
        SavedFP["Saved Frame Pointer (EBP / RBP)"]
        RetAddr["Saved Return Address (Points back to caller)"]
        Params["Function Arguments"]
    end

    subgraph OverflowStack["Corrupted Stack during Exploit"]
        AttackData["Attacker Shellcode Payload (64 bytes)"]
        AttackFP["Overwritten Junk EBP (8 bytes)"]
        TargetAddr["Target Address: Points to Shellcode / ROP Gadget!"]
    end
```

### Exploit Sequence:
1. Function `foo()` allocates a 64-byte stack buffer.
2. An attacker inputs 80 bytes of carefully crafted binary data.
3. The excess bytes overflow past `buf`, smash the saved Frame Pointer, and overwrite the **Saved Return Address**.
4. When `foo()` executes `RET`, the CPU does not return to the caller; instead, the instruction pointer (`RIP`) jumps directly into the attacker's shellcode with full process privileges!

### Modern Operating System Mitigations:
1. **Stack Canaries**: Compiler inserts a random secret value before the return address. Before returning, the function verifies the canary is untouched; if altered, it immediately halts (`__stack_chk_fail`).
2. **$W \\oplus X$ (Write XOR Execute / NX Bit)**: Hardware MMU bit marks memory pages as either writable OR executable, but never both. Stack memory cannot execute code.
3. **ASLR (Address Space Layout Randomization)**: The OS randomizes base addresses of stack, heap, and libraries on every program execution, preventing attackers from predicting hardcoded memory addresses.
""",

    "system-threats": """# System & Network Threats: Worms, Port Scans & Denial of Service

## A. Learning Objectives
- Formulate systemic security attacks: Worms, Port Scanning, Denial of Service (DoS), and Distributed Denial of Service (DDoS).
- Contrast the infection and propagation mechanisms of **Worms** versus **Viruses**.
- Analyze network amplification and botnet architectures.

## B. Viruses vs Worms Comparison Table

| Dimension | Computer Virus | Computer Worm |
| :--- | :--- | :--- |
| **Host Requirement** | Requires a host executable file to attach to | Standalone, self-contained executable program |
| **Human Intervention** | Requires user action (e.g., running infected program) | Self-propagating across network with **zero user action** |
| **Spread Mechanism** | File copying, email attachments, USB transfer | Exploits network daemon vulnerabilities automatically |
| **Propagation Speed** | Moderate (human speed) | Exponentially rapid (scans millions of IP addresses/sec) |
| **Historic Examples** | CIH, Melissa, ILOVEYOU | Morris Worm (1988), Code Red, WannaCry (2017) |

---

## C. Denial of Service (DoS) & Distributed DoS (DDoS)
A Denial of Service attack attempts to make a server, service, or network infrastructure unavailable to its intended legitimate users.

```mermaid
flowchart TD
    Attacker["Command & Control Server (Attacker)"] --> Bot1["Bot / Zombie 1 (Compromised IoT)"]
    Attacker --> Bot2["Bot / Zombie 2 (Compromised Server)"]
    Attacker --> Bot3["Bot / Zombie N (Compromised PC)"]
    Bot1 -->|Volumetric Traffic Flood| Target["Victim University Web Server (Crashes under overload)"]
    Bot2 -->|SYN Flood / DNS Amplification| Target
    Bot3 -->|HTTP Request Flood| Target
```

### Common Attack Vectors:
1. **SYN Flood**: Exploits the TCP 3-way handshake by sending thousands of SYN packets with spoofed source IPs without sending the final ACK. The victim server exhausts its TCP connection backlog queue.
2. **DNS / NTP Amplification**: Attacker sends small requests with the victim's spoofed source IP to publicly open DNS resolvers, which respond with massive multi-kilobyte responses flooding the victim's link.
3. **Application-Layer Floods (HTTP GET Floods)**: Thousands of bots issue resource-intensive database search queries, saturating CPU and database connections.
""",

    "intrusion-detection": """# Intrusion Detection Systems (IDS) & Cryptographic Principles

## A. Learning Objectives
- Formulate the architecture and objectives of **Intrusion Detection Systems (IDS)** and **Intrusion Prevention Systems (IPS)**.
- Contrast **Signature-Based (Knowledge-Based) Detection** with **Anomaly-Based (Behavioral) Detection**.
- Analyze the operational trade-off between **False Positives** (Type I error) and **False Negatives** (Type II error).
- Distinguish between Host-based IDS (HIDS) and Network-based IDS (NIDS).

## B. Detection Methodologies

```mermaid
flowchart TD
    Traffic["Network Packets & System Logs"] --> Engine{"Detection Engine"}
    Engine -->|Matches known attack patterns| Sig["1. Signature-Based Detection<br/>- Fast, deterministic<br/>- Zero false positives on known attacks<br/>- Completely blind to Zero-Day exploits"]
    Engine -->|Deviates from baseline profile| Anom["2. Anomaly-Based Detection<br/>- Builds statistical baseline of normal activity<br/>- Flags statistical outliers<br/>- Can detect brand new Zero-Day attacks<br/>- Higher false alarm rate"]
```

---

## C. The False Positive vs False Negative Dilemma

```mermaid
flowchart LR
    subgraph Matrix["IDS Decision Matrix"]
        TP["True Positive: Real attack correctly alerted"]
        TN["True Negative: Normal traffic correctly ignored"]
        FP["False Positive (Type I): Normal traffic flagged as attack (Alarm fatigue)"]
        FN["False Negative (Type II): Real attack undetected (Catastrophic breach!)"]
    end
```

- In security operations, **False Negatives are fatal** (an attacker infiltrates the network completely unnoticed).
- However, if an IDS has too many **False Positives**, security analysts experience alert fatigue and begin ignoring all alarms. Tuning detection thresholds is an engineering balancing act.

## D. HIDS vs NIDS Architecture
1. **NIDS (Network Intrusion Detection System)**:
   - Positioned at network perimeter / switch SPAN mirror ports (e.g., Snort, Zeek).
   - Inspects packet headers, payload signatures, and port patterns across the entire network segment.
   - Limitation: Cannot inspect encrypted payloads (TLS/HTTPS traffic).
2. **HIDS (Host-Based Intrusion Detection System)**:
   - Installed locally on the target server/endpoint (e.g., OSSEC, auditd, Wazuh).
   - Monitors kernel system calls, file integrity checksums (`tripwire`), authentication logs (`/var/log/auth.log`), and privilege escalations.
   - Can inspect unencrypted operations directly at the system call boundary.
"""
}

for topic_id, content in LESSONS.items():
    file_path = os.path.join(LESSONS_DIR, f"{topic_id}.md")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")
    print(f"Generated Unit 4 lesson: {topic_id}.md ({len(content)} chars)")

print(f"Successfully generated all {len(LESSONS)} Unit 4 theoretical lessons.")
