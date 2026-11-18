# Directory Structures & Path Traversal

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
  - **Absolute Path**: Begins at the root (`/home/student/os/lab1.c` or `C:\Users\Student\`).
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
