# Allocation of Frames & Global vs Local Replacement

## A. Learning Objectives
- Formulate how the operating system partitions physical memory frames among competing processes.
- Understand the architectural constraints that govern the **Minimum Number of Frames** required per process.
- Calculate frame distributions using **Equal Allocation** vs **Proportional Allocation**.
- Differentiate between **Global Replacement** and **Local Replacement** policies.

## B. Minimum & Maximum Number of Frames
An operating system cannot assign arbitrarily few frames to a process.
1. **Minimum Frame Allocation**:
   - Dictated strictly by the computer's CPU instruction-set architecture (ISA).
   - A single instruction may reference multiple memory operands simultaneously (e.g., an indirect addressing move instruction requires 1 frame for the instruction, 1 frame for the pointer, and 1 frame for the operand).
   - If fewer frames are allocated than the worst-case single instruction requirement, an instruction can never complete, trapping in an infinite page fault loop!
2. **Maximum Frame Allocation**:
   - Bounded by total available physical memory frames.

## C. Frame Allocation Strategies

### 1. Equal Allocation
Given $m$ total available frames and $n$ running processes, each process receives an equal share:
$$s_i = \lfloor \frac{m}{n} \rfloor$$

*Drawback*: A tiny utility command like `cat` gets the same frame quota as a massive database engine or compiler, causing severe internal frame waste for the small utility and paging starvation for the large engine.

### 2. Proportional Allocation
Frames are allocated dynamically in direct proportion to each process's virtual memory footprint $s_i$.
Let:
- $p_i$: Virtual memory size of process $P_i$.
- $S = \sum_{i=1}^n p_i$: Sum of all processes' virtual memory demands.
- $m$: Total available physical frames.

The allocation $a_i$ for process $P_i$ is:
$$a_i = \lfloor \frac{p_i}{S} \times m \rfloor$$

---

## D. Step-by-Step Solved Problem
> **Exam Problem**: Suppose total physical RAM has 140 frames. The OS kernel reserves 20 frames for its own data structures. There are three concurrent user processes with virtual memory demands:
> - $P_1 = 120$ pages
> - $P_2 = 180$ pages
> - $P_3 = 300$ pages
> Calculate the number of frames allocated to each process under (a) Equal Allocation, and (b) Proportional Allocation.

**Solution**:
1. Available user frames: $m = 140 - 20 = 120\text{ frames}$.
2. Total demand:
   $$S = p_1 + p_2 + p_3 = 120 + 180 + 300 = 600\text{ pages}$$

**(a) Equal Allocation**:
$$s_1 = s_2 = s_3 = \frac{120}{3} = 40\text{ frames each}$$

**(b) Proportional Allocation**:
- For $P_1$:
  $$a_1 = \frac{120}{600} \times 120 = 0.20 \times 120 = 24\text{ frames}$$
- For $P_2$:
  $$a_2 = \frac{180}{600} \times 120 = 0.30 \times 120 = 36\text{ frames}$$
- For $P_3$:
  $$a_3 = \frac{300}{600} \times 120 = 0.50 \times 120 = 60\text{ frames}$$

Verification: $24 + 36 + 60 = 120\text{ frames}$. Every frame is accounted for.

---

## E. Global vs Local Page Replacement

| Dimension | Global Replacement | Local Replacement |
| :--- | :--- | :--- |
| **Victim Selection Pool** | Any frame across any process in the entire system | Only frames currently allocated to the faulting process |
| **Process Autonomy** | One ill-behaved process can steal frames and degrade others | Each process's page-fault rate is isolated from external interference |
| **System Throughput** | Generally higher throughput because active processes grab frames dynamically | Can underutilize memory if a process receives too many idle frames |
| **Thrashing Susceptibility** | High (thrashing cascades rapidly across all processes) | Low (thrashing is contained strictly within the offending process) |

## F. Quick Revision Points
- Minimum frame count is an **architectural necessity** (governed by addressing modes).
- Proportional allocation prevents small processes from hoarding frames.
- High-priority processes can be allocated extra frames to minimize I/O stalls during critical execution.
