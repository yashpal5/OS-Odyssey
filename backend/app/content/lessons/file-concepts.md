# File Concept, Attributes & Operations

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
