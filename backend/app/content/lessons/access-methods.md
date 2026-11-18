# File Access Methods: Sequential, Direct & Indexed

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
- **Mechanism**: The file is viewed as a numbered sequence of fixed-size blocks or records ($0, 1, 2, \dots, N$). A program can read or write any block immediately in arbitrary order.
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
| **Pointer Movement** | Monotonic increment (`offset++`) | Arbitrary jump (`seek(n)`) | Key lookup $\rightarrow$ pointer jump |
| **Search Time** | $O(N)$ linear scan | $O(1)$ if block number is known | $O(\log K) + O(1)$ |
| **Hardware Requirement** | Sequential tape or disk | Random-access disk / NVMe SSD | Random-access disk / NVMe SSD |
| **Storage Overhead** | Zero extra overhead | Minor (block alignment) | Index structure space overhead |
| **Primary Example** | Compilers, audio streaming, `.log` files | Relational DB engine, VM virtual disk (`.qcow2`) | Banking account lookup by Account ID |

## D. Exam Review Question
*How can direct access be simulated on a sequential access medium?*
- By reading and discarding all intervening records until the desired block is reached ($O(N)$ sequential skip), which is extremely slow on tape media.
