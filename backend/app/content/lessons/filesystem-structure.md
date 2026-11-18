# File-System Structure, Implementation & Virtual File System (VFS)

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
