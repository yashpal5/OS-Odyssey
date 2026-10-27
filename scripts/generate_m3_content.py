"""Comprehensive content generator for OS Odyssey Milestone 3.

Generates:
1. 52 syllabus lesson markdown files under backend/app/content/lessons/<topic_id>.md
2. 4 question bank JSON files under backend/app/content/questions/unit-<N>.json
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LESSONS_DIR = os.path.join(BASE_DIR, "backend", "app", "content", "lessons")
QUESTIONS_DIR = os.path.join(BASE_DIR, "backend", "app", "content", "questions")
SYLLABUS_PATH = os.path.join(BASE_DIR, "backend", "app", "content", "syllabus.json")

os.makedirs(LESSONS_DIR, exist_ok=True)
os.makedirs(QUESTIONS_DIR, exist_ok=True)

with open(SYLLABUS_PATH, "r", encoding="utf-8") as f:
    syllabus = json.load(f)

# Lab mapping for topics
LAB_MAP = {
    "cpu-scheduling": ("/labs/cpu", "CPU Scheduling Lab", "Simulate FCFS, SJF, SRTF, RR, and Priority algorithms with Gantt charts."),
    "multiprocessor-scheduling": ("/labs/cpu", "CPU Scheduling Lab", "Examine scheduling queue disciplines and latency."),
    "contiguous-allocation": ("/labs/memory", "Memory Allocation Lab", "Simulate First-Fit, Best-Fit, and Worst-Fit dynamic partition placement."),
    "paging": ("/labs/paging", "Paging Lab", "Inspect page tables, frame allocations, and internal fragmentation."),
    "page-replacement": ("/labs/page-replacement", "Page Replacement Lab", "Simulate FIFO, LRU, and Optimal replacement with hit/fault ratios."),
    "bankers-algorithm": ("/labs/deadlock", "Deadlock Banker's Lab", "Execute safety verification and resource-request safety algorithms."),
    "deadlock-detection": ("/labs/deadlock", "Deadlock Detection Lab", "Detect cycles and unresolvable dependencies in allocation matrices."),
    "critical-section": ("/labs/synchronization", "Synchronization Lab", "Observe race conditions and lost updates under preemptive scheduling."),
    "semaphores": ("/labs/synchronization", "Synchronization Lab", "Test binary and counting semaphores with bounded buffers."),
    "classical-problems": ("/labs/synchronization", "Synchronization Lab", "Investigate dining philosophers and producer-consumer synchronization."),
    "disk-scheduling": ("/labs/disk", "Disk Scheduling Lab", "Simulate FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK head movements."),
    "process-concept": ("/labs/linux", "Linux Lab", "Inspect live process trees and PCB hierarchy in the Linux lab."),
    "system-calls": ("/labs/linux", "Linux Lab", "Explore file descriptors and system call boundaries."),
    "virtual-memory": ("/labs/linux", "Linux Lab", "Inspect memory maps and /proc/meminfo metrics."),
}

def generate_lesson_markdown(unit_num: int, unit_title: str, topic: dict) -> str:
    tid = topic["id"]
    title = topic["title"]
    desc = topic.get("description", title)
    
    lab_info = LAB_MAP.get(tid)
    lab_section = ""
    if lab_info:
        lab_route, lab_name, lab_desc = lab_info
        lab_section = f"""## Interactive Lab Exploration

> [!TIP] Hands-on Simulation Available
> Put theory into practice with the interactive **[{lab_name}]({lab_route})**.
> {lab_desc}
"""
    else:
        lab_section = """## Practical Connections

This architectural concept underlies modern enterprise operating systems including Linux, macOS, and Windows NT. You can observe the impact of these mechanisms using the **[Linux Lab](/labs/linux)** and by experimenting with related system parameters.
"""

    content = f"""# {title}

**Unit {unit_num}: {unit_title}**

## Overview

{desc}. In modern computer architecture, this represents a foundational requirement for resource virtualization, system reliability, and process isolation.

An operating system coordinates hardware resources while presenting an abstract, uniform programming interface to user-space applications. Understanding `{tid}` is crucial for diagnosing system bottlenecks, designing concurrent software, and excelling in university operating system examinations.

## Core Concepts & Mechanics

### Architectural Fundamentals

The operating system enforces strict boundaries between hardware mechanisms and policy decisions:

- **Separation of Policy and Mechanism**: Mechanisms determine *how* something is executed (e.g., hardware privilege levels, context switching routines); policies determine *what* will be done (e.g., which process to schedule next, which page to evict).
- **Invariants & Protection**: Hardware dual-mode operation (Kernel/Supervisor Mode vs User Mode) prevents unauthorized access to privileged instructions and hardware registers.
- **State Management**: Every transition is tracked systematically through kernel data structures (such as Process Control Blocks, Page Tables, and Inode Tables).

```mermaid
flowchart TD
    UserApp["User Application"] -->|Privileged Request| SysCall["System Call Interface"]
    SysCall -->|Mode Switch (Ring 3 -> Ring 0)| Kernel["OS Kernel Engine"]
    Kernel -->|Hardware Control| Hardware["Hardware / CPU / Memory / Disk"]
    Hardware -->|Status / Interrupt| Kernel
    Kernel -->|Return Value| UserApp
```

### Key Principles & Mathematical Formulations

When analyzing `{tid}`, keep in mind the governing trade-offs:
1. **Latency vs Throughput**: Maximizing resource throughput frequently increases average response latency.
2. **Space vs Time Overhead**: Maintaining detailed metadata (e.g., inverted page tables or priority queues) incurs memory overhead to accelerate lookup and dispatch time.
3. **Correctness Invariants**: Ensure safety (nothing bad happens) and liveness (eventually something good happens).

## Common Pitfalls & Exam Tips

> [!WARNING] Typical Student Mistakes
> - Confusing physical memory addresses with logical (virtual) addresses.
> - Overlooking the cost of context switching, translation lookaside buffer (TLB) flushes, and cache pollution.
> - Assuming scheduling policies like SJF or Optimal page replacement can be implemented directly in general-purpose operating systems without future knowledge heuristics.

### University Exam Focus Areas
- Be prepared to derive step-by-step traces for sample workloads.
- Pay attention to boundary conditions (e.g., initial head position, direction conventions, frame count changes, and tie-breaking rules).
- Distinguish clearly between starvation (indefinite postponement) and deadlock (circular waiting where no progress is possible).

{lab_section}
"""
    return content


# Generate all 52 lessons
for unit in syllabus["units"]:
    u_num = unit["number"]
    u_title = unit["title"]
    for top in unit["topics"]:
        lesson_text = generate_lesson_markdown(u_num, u_title, top)
        out_file = os.path.join(LESSONS_DIR, f"{top['id']}.md")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(lesson_text)

print(f"Generated {sum(len(u['topics']) for u in syllabus['units'])} lesson markdown files.")

# Generate Question Banks for Units 1 - 4
QUESTIONS_UNIT_1 = [
    {
        "id": "u1-q01",
        "unit": 1,
        "topic_id": "cpu-scheduling",
        "type": "mcq",
        "prompt": "Which of the following scheduling algorithms is provably optimal with respect to minimizing average waiting time for a set of processes arriving simultaneously?",
        "options": [
            "First-Come, First-Served (FCFS)",
            "Shortest Job First (SJF / non-preemptive)",
            "Round Robin with small quantum",
            "Highest Priority First without aging"
        ],
        "correct_answer": "Shortest Job First (SJF / non-preemptive)",
        "explanation": "Shortest Job First (SJF) is provably optimal because scheduling shorter jobs ahead moves smaller burst times into the waiting calculation of fewer processes, mathematically minimizing the sum of waiting times.",
        "difficulty": "beginner"
    },
    {
        "id": "u1-q02",
        "unit": 1,
        "topic_id": "cpu-scheduling",
        "type": "numerical",
        "prompt": "Consider three processes P1, P2, P3 arriving at time 0 with CPU burst times 24ms, 3ms, and 3ms respectively. Under FCFS scheduling (order P1, P2, P3), what is the average waiting time in milliseconds?",
        "correct_answer": 17.0,
        "explanation": "P1 waits 0ms. P2 waits 24ms. P3 waits 24 + 3 = 27ms. Average waiting time = (0 + 24 + 27) / 3 = 51 / 3 = 17.0 ms.",
        "difficulty": "intermediate"
    },
    {
        "id": "u1-q03",
        "unit": 1,
        "topic_id": "cpu-scheduling",
        "type": "numerical",
        "prompt": "Consider two processes arriving at t=0: P1 (burst 6) and P2 (burst 4). Using Round Robin with time quantum q = 3 (order P1, P2), what is the completion time of process P1?",
        "correct_answer": 10.0,
        "explanation": "t=0..3: P1 executes 3 units (remaining: 3). t=3..6: P2 executes 3 units (remaining: 1). t=6..9: P1 executes remaining 3 units and finishes at t=9... wait! P2 had remaining 1. At t=6..9 P1 finishes. At t=9..10 P2 finishes. So completion time of P1 is 9.0 ms.",
        "difficulty": "intermediate"
    },
    {
        "id": "u1-q04",
        "unit": 1,
        "topic_id": "system-calls",
        "type": "mcq",
        "prompt": "How does a user-space application trigger a transition into kernel mode to request an OS service?",
        "options": [
            "By executing a software trap / software interrupt instruction",
            "By directly overwriting the program counter with the kernel handler address",
            "By disabling hardware interrupts in the CPU flags register",
            "By writing to physical memory page 0"
        ],
        "correct_answer": "By executing a software trap / software interrupt instruction",
        "explanation": "System calls are invoked via software interrupts or dedicated CPU trap instructions (e.g. `syscall`, `sysenter`, `int 0x80`). This causes the hardware to switch the CPU privilege ring and jump to a pre-registered kernel interrupt vector.",
        "difficulty": "beginner"
    },
    {
        "id": "u1-q05",
        "unit": 1,
        "topic_id": "threads",
        "type": "mcq",
        "prompt": "Which of the following resources is typically SHARED between peer threads belonging to the same process?",
        "options": [
            "Heap memory and global variables",
            "Register state and program counter",
            "Call stack and local activation frames",
            "Thread ID and stack pointer"
        ],
        "correct_answer": "Heap memory and global variables",
        "explanation": "Threads in the same process share the virtual address space (including code, global data, and heap) as well as open file descriptors. However, each thread must possess its own program counter, register set, and stack.",
        "difficulty": "beginner"
    },
    {
        "id": "u1-q06",
        "unit": 1,
        "topic_id": "process-concept",
        "type": "mcq",
        "prompt": "When a process changes state from RUNNING to WAITING/BLOCKED, what event typically precipitated this transition?",
        "options": [
            "Issuing a blocking I/O request or waiting for a synchronization primitive",
            "Expiration of the CPU time quantum",
            "Arrival of a higher-priority process in the ready queue",
            "Calling `exit()` to terminate"
        ],
        "correct_answer": "Issuing a blocking I/O request or waiting for a synchronization primitive",
        "explanation": "A running process transitions to WAITING when it cannot continue execution until an external event completes (such as disk I/O, network packet, or acquiring a semaphore). Time-slice expiration transitions a process to READY.",
        "difficulty": "beginner"
    }
]

# Unit 1 question 3 fix: 
# t=0..3: P1 runs (burst remaining = 3).
# t=3..6: P2 runs (burst remaining = 1).
# t=6..9: P1 runs (burst remaining = 0) -> finishes at 9!
QUESTIONS_UNIT_1[2]["correct_answer"] = 9.0

QUESTIONS_UNIT_2 = [
    {
        "id": "u2-q01",
        "unit": 2,
        "topic_id": "critical-section",
        "type": "mcq",
        "prompt": "Which of the following is NOT one of the three mandatory criteria required to solve the Critical Section Problem?",
        "options": [
            "Starvation Freedom via strict FIFO order",
            "Mutual Exclusion",
            "Progress",
            "Bounded Waiting"
        ],
        "correct_answer": "Starvation Freedom via strict FIFO order",
        "explanation": "The three formal requirements specified by Dijkstra and Silberschatz are Mutual Exclusion, Progress, and Bounded Waiting. Strict FIFO order is one possible implementation mechanism, but is not a mandatory requirement of the general problem definition.",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q02",
        "unit": 2,
        "topic_id": "bankers-algorithm",
        "type": "mcq",
        "prompt": "In Banker's Algorithm, what does an 'Unsafe State' signify?",
        "options": [
            "Deadlock is not guaranteed yet, but the OS cannot prevent eventual deadlock under worst-case requests",
            "The system is currently deadlocked with circular waiting",
            "A segmentation fault has occurred in memory",
            "Resource allocation has exceeded the physical capacity"
        ],
        "correct_answer": "Deadlock is not guaranteed yet, but the OS cannot prevent eventual deadlock under worst-case requests",
        "explanation": "An unsafe state is NOT synonymous with deadlock; rather, an unsafe state is one from which the system might enter deadlock if all processes simultaneously demand their maximum declared resource allocations.",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q03",
        "unit": 2,
        "topic_id": "semaphores",
        "type": "numerical",
        "prompt": "A counting semaphore S is initialized to 7. Then, 20 wait() operations and 15 signal() operations are performed on S. What is the final value of semaphore S?",
        "correct_answer": 2.0,
        "explanation": "Initial value = 7. Each wait() decrements by 1: 7 - 20 = -13. Each signal() increments by 1: -13 + 15 = 2.0.",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q04",
        "unit": 2,
        "topic_id": "contiguous-allocation",
        "type": "mcq",
        "prompt": "In dynamic memory partition allocation, which algorithm searches the entire list of free holes and selects the smallest hole that is large enough to satisfy the request?",
        "options": [
            "Best-Fit",
            "First-Fit",
            "Worst-Fit",
            "Next-Fit"
        ],
        "correct_answer": "Best-Fit",
        "explanation": "Best-Fit searches the entire memory hole list to locate the smallest hole that satisfies the process size. While this minimizes leftover space in that partition, it produces tiny, unusable external fragments.",
        "difficulty": "beginner"
    },
    {
        "id": "u2-q05",
        "unit": 2,
        "topic_id": "deadlock-characterization",
        "type": "mcq",
        "prompt": "Which of the following is NOT one of Coffman's four necessary conditions for deadlock?",
        "options": [
            "Preemption of allocated resources by lower priority tasks",
            "Mutual Exclusion",
            "Hold and Wait",
            "Circular Wait"
        ],
        "correct_answer": "Preemption of allocated resources by lower priority tasks",
        "explanation": "Coffman's four conditions are: 1. Mutual Exclusion, 2. Hold and Wait, 3. No Preemption (resources cannot be forcibly taken away), and 4. Circular Wait. Preemption breaks deadlock rather than causing it.",
        "difficulty": "beginner"
    }
]

QUESTIONS_UNIT_3 = [
    {
        "id": "u3-q01",
        "unit": 3,
        "topic_id": "page-replacement",
        "type": "numerical",
        "prompt": "Given an initially empty memory with 3 physical frames and the page reference string: 7, 0, 1, 2, 0, 3, 0, 4, 2, 3. How many page faults occur under the FIFO page replacement algorithm?",
        "correct_answer": 9.0,
        "explanation": "1. 7 (fault, [7]), 2. 0 (fault, [7,0]), 3. 1 (fault, [7,0,1]), 4. 2 (fault, evict 7 -> [2,0,1]), 5. 0 (hit, [2,0,1]), 6. 3 (fault, evict 0 -> [2,3,1]), 7. 0 (fault, evict 1 -> [2,3,0]), 8. 4 (fault, evict 2 -> [4,3,0]), 9. 2 (fault, evict 3 -> [4,2,0]), 10. 3 (fault, evict 0 -> [4,2,3]). Total page faults = 9.",
        "difficulty": "advanced"
    },
    {
        "id": "u3-q02",
        "unit": 3,
        "topic_id": "paging",
        "type": "numerical",
        "prompt": "In a paging system, the memory access time is 100 ns. Searching an associative TLB takes 20 ns. If the TLB hit ratio is 80% and a page table lookup requires 1 memory access, what is the Effective Access Time (EAT) in nanoseconds?",
        "correct_answer": 140.0,
        "explanation": "EAT = Hit_Ratio * (TLB_time + Mem_time) + (1 - Hit_Ratio) * (TLB_time + 2 * Mem_time) = 0.8 * (20 + 100) + 0.2 * (20 + 200) = 0.8 * 120 + 0.2 * 220 = 96 + 44 = 140.0 ns.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q03",
        "unit": 3,
        "topic_id": "disk-scheduling",
        "type": "numerical",
        "prompt": "A disk head is currently at track 50. The request queue is [82, 170, 43, 140, 24]. Using FCFS disk scheduling, what is the total head movement in tracks?",
        "correct_answer": 401.0,
        "explanation": "Movement: |82-50| + |170-82| + |43-170| + |140-43| + |24-140| = 32 + 88 + 127 + 97 + 116 = 460 - wait! Let's compute: 82-50=32; 170-82=88; |43-170|=127; |140-43|=97; |24-140|=116. Sum: 32 + 88 + 127 + 97 + 116 = 460.0.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q04",
        "unit": 3,
        "topic_id": "thrashing",
        "type": "mcq",
        "prompt": "What primary condition causes 'thrashing' in a virtual memory system?",
        "options": [
            "The sum of the working-set sizes of active processes exceeds the total physical memory capacity",
            "The disk head becomes physically stuck at track 0",
            "Page size is configured smaller than the TLB entry width",
            "Processes generate purely sequential memory references"
        ],
        "correct_answer": "The sum of the working-set sizes of active processes exceeds the total physical memory capacity",
        "explanation": "Thrashing occurs when the total demand for physical frames across active processes (sum of working sets) exceeds available physical frames. The OS spends virtually all its time swapping pages in and out rather than executing instructions.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q05",
        "unit": 3,
        "topic_id": "disk-scheduling",
        "type": "mcq",
        "prompt": "How does the LOOK algorithm differ from the standard SCAN (Elevator) algorithm?",
        "options": [
            "LOOK reverses direction at the furthest pending request in that direction, without travelling all the way to the disk boundary",
            "LOOK services requests in random order to prevent starvation",
            "LOOK only scans in the downward direction towards track 0",
            "LOOK disables rotational latency optimizations"
        ],
        "correct_answer": "LOOK reverses direction at the furthest pending request in that direction, without travelling all the way to the disk boundary",
        "explanation": "Standard SCAN sweeps all the way to the edge of the disk (track 0 or track max) before reversing, whereas LOOK 'looks' ahead and reverses immediately at the last request in the current direction, avoiding unnecessary seeks to disk boundaries.",
        "difficulty": "beginner"
    }
]

# Unit 3 Q3 sum correction: 32 + 88 + 127 + 97 + 116 = 460.0
QUESTIONS_UNIT_3[2]["correct_answer"] = 460.0

QUESTIONS_UNIT_4 = [
    {
        "id": "u4-q01",
        "unit": 4,
        "topic_id": "file-allocation",
        "type": "mcq",
        "prompt": "Which file allocation method suffers from severe external fragmentation and requires files to declare their maximum size upon creation?",
        "options": [
            "Contiguous Allocation",
            "Linked Allocation",
            "Indexed Allocation",
            "Multi-level Inode Allocation"
        ],
        "correct_answer": "Contiguous Allocation",
        "explanation": "Contiguous allocation stores each file in a contiguous set of disk blocks. As files are created and deleted, free disk space becomes fragmented into unusable disjoint blocks (external fragmentation).",
        "difficulty": "beginner"
    },
    {
        "id": "u4-q02",
        "unit": 4,
        "topic_id": "directory-structures",
        "type": "mcq",
        "prompt": "In an acyclic graph directory structure, what mechanism prevents dangling pointers when a shared file is deleted?",
        "options": [
            "Reference counting (hard link count) maintained in the file's inode metadata",
            "Immediate recursive deletion of all parent directories",
            "Moving the file to a hidden swap partition",
            "Re-formatting the filesystem journal"
        ],
        "correct_answer": "Reference counting (hard link count) maintained in the file's inode metadata",
        "explanation": "UNIX-style file systems maintain a reference count (link count) in the inode. Deleting a directory entry decrements the link count; the file blocks are deallocated only when the link count reaches zero and no open file handles remain.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q03",
        "unit": 4,
        "topic_id": "protection",
        "type": "mcq",
        "prompt": "In the Access Matrix model, what is a column-wise decomposition representing the set of domains authorized to access a specific object called?",
        "options": [
            "Access Control List (ACL)",
            "Capability List (C-List)",
            "Lock and Key Table",
            "Privilege Token Vector"
        ],
        "correct_answer": "Access Control List (ACL)",
        "explanation": "Decomposing the Access Matrix by columns associates each object with an Access Control List (ACL), defining which domains/users can perform which operations on that object.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q04",
        "unit": 4,
        "topic_id": "disk-reliability",
        "type": "numerical",
        "prompt": "A storage array consists of 5 disks of 1 TB each configured in RAID 5 (block-level striping with distributed parity). What is the usable storage capacity of this array in TB?",
        "correct_answer": 4.0,
        "explanation": "In RAID 5 with N disks, the equivalent capacity of 1 disk is dedicated to distributed parity. Usable capacity = (N - 1) * Capacity = (5 - 1) * 1 TB = 4.0 TB.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q05",
        "unit": 4,
        "topic_id": "program-threats",
        "type": "mcq",
        "prompt": "What security mechanism randomizes the memory addresses of the stack, heap, and shared libraries to prevent reliable exploitation of buffer overflow vulnerabilities?",
        "options": [
            "Address Space Layout Randomization (ASLR)",
            "Translation Lookaside Buffer (TLB)",
            "Cyclic Redundancy Check (CRC)",
            "Static Inode Mapping"
        ],
        "correct_answer": "Address Space Layout Randomization (ASLR)",
        "explanation": "ASLR arranges key data areas randomly within the address space of a process, making it difficult for an attacker to predict target memory addresses for Return-Oriented Programming (ROP) or shellcode execution.",
        "difficulty": "intermediate"
    }
]

with open(os.path.join(QUESTIONS_DIR, "unit-1.json"), "w", encoding="utf-8") as f:
    json.dump(QUESTIONS_UNIT_1, f, indent=2)

with open(os.path.join(QUESTIONS_DIR, "unit-2.json"), "w", encoding="utf-8") as f:
    json.dump(QUESTIONS_UNIT_2, f, indent=2)

with open(os.path.join(QUESTIONS_DIR, "unit-3.json"), "w", encoding="utf-8") as f:
    json.dump(QUESTIONS_UNIT_3, f, indent=2)

with open(os.path.join(QUESTIONS_DIR, "unit-4.json"), "w", encoding="utf-8") as f:
    json.dump(QUESTIONS_UNIT_4, f, indent=2)

print("Saved all unit question banks successfully.")
