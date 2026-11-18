"""
Build rich question banks for Units 1-4:
- Conceptual MCQs
- Step-by-step Numericals (EAT, Banker's, SJF/RR, Disk seek, RAID, Bitmap, Inode capacity)
- True/False questions
- Viva / Oral Exam questions with comprehensive model answers
"""
import json
import os

QUESTIONS_DIR = os.path.join("backend", "app", "content", "questions")
os.makedirs(QUESTIONS_DIR, exist_ok=True)

UNIT_1_QUESTIONS = [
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
        "prompt": "Consider two processes arriving at t=0: P1 (burst 6) and P2 (burst 4). Using Round Robin with time quantum q = 3 (order P1, P2), what is the completion time of process P1 in milliseconds?",
        "correct_answer": 9.0,
        "explanation": "t=0..3: P1 executes 3 units (remaining: 3). t=3..6: P2 executes 3 units (remaining: 1). t=6..9: P1 executes remaining 3 units and finishes at t=9. So completion time of P1 is 9.0 ms.",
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
        "explanation": "Software traps (such as x86 'sysenter', 'syscall', or 'int 0x80') trigger a controlled hardware mode switch, changing the CPU execution privilege level from user mode (Ring 3) to supervisor/kernel mode (Ring 0).",
        "difficulty": "beginner"
    },
    {
        "id": "u1-q05",
        "unit": 1,
        "topic_id": "process-concept",
        "type": "mcq",
        "prompt": "Which component of the Process Control Block (PCB) is restored into the CPU registers during a context switch to resume instruction execution?",
        "options": [
            "Program Counter (PC) and processor status registers",
            "The entire text segment from secondary storage",
            "The system open-file table",
            "The disk inode cache"
        ],
        "correct_answer": "Program Counter (PC) and processor status registers",
        "explanation": "The hardware context—primarily the Program Counter (pointing to the next instruction) and general-purpose CPU registers—is loaded from the target process's PCB.",
        "difficulty": "beginner"
    },
    {
        "id": "u1-q06",
        "unit": 1,
        "topic_id": "threads",
        "type": "mcq",
        "prompt": "Which resource is privately owned by each thread within a multi-threaded process rather than shared?",
        "options": [
            "Thread execution stack and CPU register state",
            "Global variables in the data segment",
            "Open file descriptors",
            "Process heap space"
        ],
        "correct_answer": "Thread execution stack and CPU register state",
        "explanation": "Threads share text, global data, heap, and open files, but each thread must maintain its private call stack (local variables, return addresses) and register state to preserve independent control flow.",
        "difficulty": "intermediate"
    },
    {
        "id": "u1-q07",
        "unit": 1,
        "topic_id": "cpu-scheduling",
        "type": "numerical",
        "prompt": "Four processes arrive at time 0 with burst times: P1=6, P2=8, P3=7, P4=3. Using non-preemptive Shortest Job First (SJF), what is the average waiting time in milliseconds?",
        "correct_answer": 7.0,
        "explanation": "SJF execution order: P4 (burst 3), P1 (burst 6), P3 (burst 7), P2 (burst 8).\nWaiting times: P4=0, P1=3, P3=3+6=9, P2=9+7=16.\nSum of wait times = 0 + 3 + 9 + 16 = 28.\nAverage waiting time = 28 / 4 = 7.0 ms.",
        "difficulty": "intermediate"
    },
    {
        "id": "u1-q08",
        "unit": 1,
        "topic_id": "os-structure",
        "type": "true_false",
        "prompt": "In a pure microkernel architecture, device drivers and file systems run in user space as servers rather than inside supervisor kernel mode.",
        "options": ["True", "False"],
        "correct_answer": "True",
        "explanation": "True. Microkernels (like Mach or seL4) minimize kernel code to basic IPC, virtual memory primitives, and low-level scheduling. File systems and drivers run in user space to maximize fault tolerance.",
        "difficulty": "beginner"
    },
    {
        "id": "u1-q09",
        "unit": 1,
        "topic_id": "process-concept",
        "type": "viva",
        "prompt": "What is the difference between a Program and a Process, and what causes a process to become a Zombie?",
        "options": [
            "A program is passive code on disk; a process is active in memory. A zombie has terminated but its PCB remains until parent calls wait().",
            "A program runs in kernel mode; a process runs in user mode. A zombie has infinite loop.",
            "A process is passive code; a program is active in memory. A zombie is swapped to disk.",
            "A program is multithreaded; a process is single-threaded. A zombie is deadlocked."
        ],
        "correct_answer": "A program is passive code on disk; a process is active in memory. A zombie has terminated but its PCB remains until parent calls wait().",
        "explanation": "A program is a passive executable file stored on secondary disk. A process is an active instance with program counter, stack, and PCB. When a child terminates, its exit status is retained in the PCB as a 'Zombie' until the parent collects it via wait() or waitpid().",
        "difficulty": "advanced"
    },
    {
        "id": "u1-q10",
        "unit": 1,
        "topic_id": "cpu-scheduling",
        "type": "true_false",
        "prompt": "Preemptive SJF scheduling is mathematically identical to Shortest Remaining Time First (SRTF).",
        "options": ["True", "False"],
        "correct_answer": "True",
        "explanation": "True. Preemptive Shortest Job First continually evaluates remaining burst times whenever a new process arrives, choosing whichever has the shortest remaining CPU time (SRTF).",
        "difficulty": "intermediate"
    }
]

UNIT_2_QUESTIONS = [
    {
        "id": "u2-q01",
        "unit": 2,
        "topic_id": "critical-section",
        "type": "mcq",
        "prompt": "Which of the following is NOT one of the three mandatory criteria for any valid solution to the Critical Section problem?",
        "options": [
            "Mutual Exclusion",
            "Progress",
            "Bounded Waiting",
            "Priority Inversion"
        ],
        "correct_answer": "Priority Inversion",
        "explanation": "The three necessary and sufficient criteria are Mutual Exclusion, Progress, and Bounded Waiting. Priority inversion is a scheduling hazard, not a solution criterion.",
        "difficulty": "beginner"
    },
    {
        "id": "u2-q02",
        "unit": 2,
        "topic_id": "semaphores",
        "type": "numerical",
        "prompt": "A counting semaphore S is initialized to 7. Then, 20 wait() operations and 15 signal() operations are performed on S in some arbitrary order. What is the final value of semaphore S?",
        "correct_answer": 2.0,
        "explanation": "Initial value = 7.\nEach wait() decrements S by 1: -20.\nEach signal() increments S by 1: +15.\nFinal S = 7 - 20 + 15 = 2.0.",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q03",
        "unit": 2,
        "topic_id": "deadlock-characterization",
        "type": "mcq",
        "prompt": "Which condition is necessary for a Deadlock to occur where a process must be holding at least one resource while waiting to acquire additional resources held by others?",
        "options": [
            "Hold and Wait",
            "Mutual Exclusion",
            "Circular Wait",
            "No Preemption"
        ],
        "correct_answer": "Hold and Wait",
        "explanation": "Hold and Wait requires that a process hold at least one resource while concurrently requesting other resources that are currently allocated to other processes.",
        "difficulty": "beginner"
    },
    {
        "id": "u2-q04",
        "unit": 2,
        "topic_id": "bankers-algorithm",
        "type": "numerical",
        "prompt": "In Banker's Algorithm, a system has 5 instances of a resource. Process P0 has Max = 4, Current Allocation = 2. What is the remaining Need for process P0?",
        "correct_answer": 2.0,
        "explanation": "Need = Max - Allocation. Need = 4 - 2 = 2.0.",
        "difficulty": "beginner"
    },
    {
        "id": "u2-q05",
        "unit": 2,
        "topic_id": "bankers-algorithm",
        "type": "mcq",
        "prompt": "If a system is in an 'Unsafe State' under Banker's algorithm, what does it mean?",
        "options": [
            "A deadlock is possible, but the system is not necessarily currently deadlocked.",
            "All processes are currently deadlocked.",
            "The system cannot allocate any memory.",
            "A hardware bus fault has occurred."
        ],
        "correct_answer": "A deadlock is possible, but the system is not necessarily currently deadlocked.",
        "explanation": "An unsafe state is not equivalent to a deadlock. An unsafe state simply means the operating system cannot guarantee that all processes will finish if they simultaneously request their maximum claims. Deadlock is a subset of unsafe states.",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q06",
        "unit": 2,
        "topic_id": "contiguous-allocation",
        "type": "mcq",
        "prompt": "Which dynamic storage-allocation strategy allocates the smallest free hole that is big enough for the request, leaving behind tiny unusable holes?",
        "options": [
            "Best Fit",
            "First Fit",
            "Worst Fit",
            "Next Fit"
        ],
        "correct_answer": "Best Fit",
        "explanation": "Best Fit searches the entire list of free holes and picks the smallest hole that satisfies the request. This minimizes wasted space in that block but produces tiny, scattered fragments that cannot satisfy future requests.",
        "difficulty": "beginner"
    },
    {
        "id": "u2-q07",
        "unit": 2,
        "topic_id": "paging",
        "type": "numerical",
        "prompt": "In a paging system, the page size is 2 KB (2048 bytes). A process generates a logical address 5320. What is the page number?",
        "correct_answer": 2.0,
        "explanation": "Page Number = floor(Logical Address / Page Size) = floor(5320 / 2048) = floor(2.5976) = 2.0. (Offset is 5320 - 2 * 2048 = 1224).",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q08",
        "unit": 2,
        "topic_id": "paging",
        "type": "numerical",
        "prompt": "In the same system (Page size 2048 bytes, Logical Address 5320), what is the page offset (in bytes)?",
        "correct_answer": 1224.0,
        "explanation": "Offset d = Logical Address mod Page Size = 5320 mod 2048 = 5320 - (2 * 2048) = 5320 - 4096 = 1224.0 bytes.",
        "difficulty": "intermediate"
    },
    {
        "id": "u2-q09",
        "unit": 2,
        "topic_id": "critical-section",
        "type": "viva",
        "prompt": "Explain Peterson's algorithm. Why does it fail on modern out-of-order superscalar processors without memory barriers?",
        "options": [
            "Modern CPUs reorder independent store and load instructions; without a memory barrier, flag and turn writes become visible out-of-order.",
            "Peterson's algorithm requires hardware interrupts to be disabled permanently.",
            "It only works with 3 or more processes.",
            "It causes mutual exclusion to be violated by allocating duplicate memory."
        ],
        "correct_answer": "Modern CPUs reorder independent store and load instructions; without a memory barrier, flag and turn writes become visible out-of-order.",
        "explanation": "Peterson's algorithm relies on strict sequential consistency of reads and writes to 'flag' and 'turn'. Modern processors reorder memory operations for pipeline performance, allowing both threads to read flag[j]==false before their writes become visible, violating mutual exclusion unless explicit memory barriers (fences) are used.",
        "difficulty": "advanced"
    },
    {
        "id": "u2-q10",
        "unit": 2,
        "topic_id": "deadlock-characterization",
        "type": "true_false",
        "prompt": "If a Resource Allocation Graph contains a cycle and every resource type has exactly one single instance, then a deadlock definitely exists.",
        "options": ["True", "False"],
        "correct_answer": "True",
        "explanation": "True. For single-instance resource systems, a cycle in the Resource Allocation Graph is both a necessary and sufficient condition for deadlock.",
        "difficulty": "intermediate"
    }
]

UNIT_3_QUESTIONS = [
    {
        "id": "u3-q01",
        "unit": 3,
        "topic_id": "demand-paging",
        "type": "numerical",
        "prompt": "Normal memory access time is 100 ns. Page fault service time is 10,000,000 ns (10 ms). If 1 out of every 10,000 memory accesses causes a page fault, calculate the Effective Access Time (EAT) in nanoseconds.",
        "correct_answer": 1099.99,
        "explanation": "p = 1 / 10000 = 0.0001.\nEAT = (1 - p) * ma + p * PFT = (1 - 0.0001) * 100 + 0.0001 * 10,000,000 = 0.9999 * 100 + 1000 = 99.99 + 1000 = 1099.99 ns.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q02",
        "unit": 3,
        "topic_id": "page-replacement",
        "type": "mcq",
        "prompt": "Which page replacement algorithm can suffer from Belady's Anomaly where allocating more physical frames results in more page faults?",
        "options": [
            "First-In First-Out (FIFO)",
            "Least Recently Used (LRU)",
            "Optimal Page Replacement (OPT)",
            "Least Frequently Used (LFU)"
        ],
        "correct_answer": "First-In First-Out (FIFO)",
        "explanation": "FIFO is not a stack algorithm, meaning the set of pages in memory with n frames is not guaranteed to be a subset of pages with n+1 frames. FIFO can exhibit Belady's Anomaly.",
        "difficulty": "beginner"
    },
    {
        "id": "u3-q03",
        "unit": 3,
        "topic_id": "page-replacement",
        "type": "numerical",
        "prompt": "Given reference string: 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5 with 3 physical frames initially empty. Using FIFO, what is the total number of page faults?",
        "correct_answer": 9.0,
        "explanation": "Tracing FIFO with 3 frames:\n1 [1] (F)\n2 [1,2] (F)\n3 [1,2,3] (F)\n4 [4,2,3] (F - replaces 1)\n1 [4,1,3] (F - replaces 2)\n2 [4,1,2] (F - replaces 3)\n5 [5,1,2] (F - replaces 4)\n1 [5,1,2] (H)\n2 [5,1,2] (H)\n3 [5,3,2] (F - replaces 1)\n4 [5,3,4] (F - replaces 2)\n5 [5,3,4] (H)\nTotal Faults = 9.0.",
        "difficulty": "advanced"
    },
    {
        "id": "u3-q04",
        "unit": 3,
        "topic_id": "disk-scheduling",
        "type": "numerical",
        "prompt": "A disk head is at cylinder 53. Requests arrive in order: 98, 183, 37, 122. Under FCFS scheduling, calculate total head movement in cylinders.",
        "correct_answer": 361.0,
        "explanation": "|98 - 53| = 45\n|183 - 98| = 85\n|37 - 183| = 146\n|122 - 37| = 85\nTotal head movement = 45 + 85 + 146 + 85 = 361.0 cylinders.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q05",
        "unit": 3,
        "topic_id": "disk-scheduling",
        "type": "mcq",
        "prompt": "What is the primary difference between SCAN and LOOK disk scheduling algorithms?",
        "options": [
            "SCAN travels to the physical disk boundary; LOOK reverses direction at the last pending request.",
            "LOOK services requests in reverse order; SCAN services them in arrival order.",
            "SCAN is for magnetic disks; LOOK is for solid state drives.",
            "LOOK causes indefinite starvation; SCAN does not."
        ],
        "correct_answer": "SCAN travels to the physical disk boundary; LOOK reverses direction at the last pending request.",
        "explanation": "SCAN moves all the way to the end of the disk platter (e.g. cylinder 199) before reversing, whereas LOOK checks ('looks') if there are any further requests ahead and reverses at the highest/lowest pending request without traveling to the physical end.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q06",
        "unit": 3,
        "topic_id": "thrashing",
        "type": "mcq",
        "prompt": "What primary event signals that an operating system has entered Thrashing?",
        "options": [
            "CPU utilization collapses while paging/swap disk I/O activity spikes near 100%.",
            "The computer CPU runs at 100% processing instructions continuously.",
            "The network connection is severed.",
            "The physical RAM hardware burns out."
        ],
        "correct_answer": "CPU utilization collapses while paging/swap disk I/O activity spikes near 100%.",
        "explanation": "Thrashing occurs when the sum of process working sets exceeds physical RAM. Processes spend all their time blocked waiting for page fault I/O, driving CPU utilization down to near zero while swap disk utilization saturates.",
        "difficulty": "beginner"
    },
    {
        "id": "u3-q07",
        "unit": 3,
        "topic_id": "disk-reliability",
        "type": "numerical",
        "prompt": "An array of five 2 TB disks (N=5, S=2 TB) is configured as RAID 5. What is the usable storage capacity in Terabytes?",
        "correct_answer": 8.0,
        "explanation": "Usable capacity for RAID 5 is (N - 1) * S, because one disk equivalent is dedicated to distributed parity.\nCapacity = (5 - 1) * 2 TB = 4 * 2 TB = 8.0 TB.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q08",
        "unit": 3,
        "topic_id": "io-devices",
        "type": "true_false",
        "prompt": "Direct Memory Access (DMA) requires the CPU to execute an interrupt service routine for every individual byte transferred across the system bus.",
        "options": ["True", "False"],
        "correct_answer": "False",
        "explanation": "False. DMA transfers entire blocks of memory directly between peripheral controller and RAM without CPU intervention per byte. The CPU is interrupted only once when the entire block transfer completes.",
        "difficulty": "beginner"
    },
    {
        "id": "u3-q09",
        "unit": 3,
        "topic_id": "frame-allocation",
        "type": "numerical",
        "prompt": "A system has 100 free physical frames. Three processes have virtual memory demands: P1=40 pages, P2=60 pages, P3=100 pages (total 200). Under proportional allocation, how many frames are allocated to P1?",
        "correct_answer": 20.0,
        "explanation": "Total demand S = 40 + 60 + 100 = 200 pages.\nAvailable frames m = 100.\nAllocation for P1 = (40 / 200) * 100 = 0.20 * 100 = 20.0 frames.",
        "difficulty": "intermediate"
    },
    {
        "id": "u3-q10",
        "unit": 3,
        "topic_id": "page-replacement",
        "type": "viva",
        "prompt": "Why is Optimal Page Replacement (OPT/MIN) impossible to implement in a real-world general-purpose operating system?",
        "options": [
            "It requires future knowledge of which pages will be referenced, which an OS cannot predict online.",
            "It requires infinite physical RAM frames.",
            "It causes Belady's Anomaly on multi-core processors.",
            "It cannot handle dirty/modified pages."
        ],
        "correct_answer": "It requires future knowledge of which pages will be referenced, which an OS cannot predict online.",
        "explanation": "Optimal page replacement requires evicting the page that will not be accessed for the longest duration in the future. Because an OS cannot foresee future user input or branching execution paths, OPT serves only as a theoretical gold standard to benchmark practical algorithms like LRU.",
        "difficulty": "intermediate"
    }
]

UNIT_4_QUESTIONS = [
    {
        "id": "u4-q01",
        "unit": 4,
        "topic_id": "file-allocation",
        "type": "numerical",
        "prompt": "A UNIX inode has 12 direct block pointers, 1 single indirect, 1 double indirect, and 1 triple indirect pointer. Disk block size is 4 KB and each pointer is 4 bytes. How many block pointers fit in a single indirect block?",
        "correct_answer": 1024.0,
        "explanation": "Pointers per block = Block Size / Pointer Size = 4096 bytes / 4 bytes = 1024.0 pointers.",
        "difficulty": "beginner"
    },
    {
        "id": "u4-q02",
        "unit": 4,
        "topic_id": "free-space-management",
        "type": "numerical",
        "prompt": "A disk drive has a capacity of 2 Terabytes (2 * 2^40 bytes) and a block size of 4 Kilobytes (4 * 2^10 bytes). Calculate the memory required for a free-space bitmap in Megabytes (MB).",
        "correct_answer": 64.0,
        "explanation": "Total blocks = 2 TB / 4 KB = (2 * 2^40) / (4 * 2^10) = 2^41 / 2^12 = 2^29 blocks.\nEach block requires 1 bit -> Bitmap size = 2^29 bits.\nIn bytes = 2^29 / 8 = 2^29 / 2^3 = 2^26 bytes.\nIn Megabytes (MB) = 2^26 / 2^20 = 2^6 MB = 64.0 MB.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q03",
        "unit": 4,
        "topic_id": "directory-structures",
        "type": "mcq",
        "prompt": "What happens when you delete the original target file that a Symbolic (Soft) Link points to?",
        "options": [
            "The symbolic link becomes a dangling link pointing to a non-existent path.",
            "The symbolic link is automatically deleted.",
            "The data remains intact because the symbolic link retains an inode reference count.",
            "The operating system raises a kernel panic."
        ],
        "correct_answer": "The symbolic link becomes a dangling link pointing to a non-existent path.",
        "explanation": "A symbolic link contains only a path string. It does not share the inode or increment the inode reference count. When the target file is deleted, the symlink remains, becoming a broken/dangling link.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q04",
        "unit": 4,
        "topic_id": "file-allocation",
        "type": "mcq",
        "prompt": "Which file allocation method suffers from severe External Fragmentation and requires compaction or file size estimation before creation?",
        "options": [
            "Contiguous Allocation",
            "Linked Allocation",
            "Indexed Allocation",
            "Inverted Allocation"
        ],
        "correct_answer": "Contiguous Allocation",
        "explanation": "Contiguous allocation requires contiguous free blocks on disk. As files are created and deleted, free disk space is broken into small holes (external fragmentation), making it impossible to allocate space for large files even when total free space is sufficient.",
        "difficulty": "beginner"
    },
    {
        "id": "u4-q05",
        "unit": 4,
        "topic_id": "protection",
        "type": "mcq",
        "prompt": "In an Access Matrix model, which real-world implementation attaches the access rights directly to the Object (file) rather than to the Subject (user)?",
        "options": [
            "Access Control List (ACL)",
            "Capability List (C-List)",
            "Role Token Table",
            "Ticket Granting Service"
        ],
        "correct_answer": "Access Control List (ACL)",
        "explanation": "An Access Control List (ACL) decomposes the access matrix by column: each object has a list of domains and the operations each domain is permitted to perform (e.g. UNIX rwxr-xr--).",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q06",
        "unit": 4,
        "topic_id": "program-threats",
        "type": "mcq",
        "prompt": "Which security vulnerability allows an attacker to overwrite the saved instruction return address on the call stack and redirect execution flow?",
        "options": [
            "Stack Buffer Overflow",
            "Denial of Service (DoS)",
            "Port Scanning",
            "Man-in-the-Middle (MitM)"
        ],
        "correct_answer": "Stack Buffer Overflow",
        "explanation": "A stack buffer overflow occurs when unchecked input writes past the boundary of a stack buffer, overwriting the saved frame pointer (EBP) and saved return address (EIP/RIP), redirecting CPU control flow to injected shellcode.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q07",
        "unit": 4,
        "topic_id": "authentication",
        "type": "true_false",
        "prompt": "Salting passwords protects against precomputed Rainbow Table attacks because each user's password is combined with a unique cryptographic random value before hashing.",
        "options": ["True", "False"],
        "correct_answer": "True",
        "explanation": "True. A salt is a random string concatenated with the password before hashing. Even if two users choose identical passwords, their stored hashes will differ completely, invalidating precomputed rainbow tables.",
        "difficulty": "beginner"
    },
    {
        "id": "u4-q08",
        "unit": 4,
        "topic_id": "system-threats",
        "type": "mcq",
        "prompt": "What is the primary difference between a Computer Virus and a Computer Worm?",
        "options": [
            "A worm self-propagates automatically across networks without user action; a virus requires a host file and human activation.",
            "A virus is hardware-based; a worm is software-based.",
            "A worm cannot replicate; a virus replicates infinitely.",
            "A virus targets the kernel; a worm only infects user applications."
        ],
        "correct_answer": "A worm self-propagates automatically across networks without user action; a virus requires a host file and human activation.",
        "explanation": "Viruses attach themselves to host executable files and require human execution to spread. Worms are standalone programs that actively scan networks and exploit remote vulnerabilities to replicate autonomously without user intervention.",
        "difficulty": "intermediate"
    },
    {
        "id": "u4-q09",
        "unit": 4,
        "topic_id": "filesystem-structure",
        "type": "viva",
        "prompt": "What is the role of the Virtual File System (VFS) in Linux? How does it support multiple file system types simultaneously?",
        "options": [
            "VFS defines standard kernel abstractions and function pointers (file_operations, inode_operations) that individual file system drivers implement.",
            "VFS stores all files in RAM so the hard disk is never accessed.",
            "VFS converts all file systems into FAT32.",
            "VFS is a backup utility that copies files to the cloud."
        ],
        "correct_answer": "VFS defines standard kernel abstractions and function pointers (file_operations, inode_operations) that individual file system drivers implement.",
        "explanation": "The Virtual File System (VFS) layer acts as an object-oriented abstraction within the kernel. It provides uniform system call interfaces (open, read, write) by dispatching calls through tables of function pointers that specific file system drivers (ext4, NTFS, NFS) implement.",
        "difficulty": "advanced"
    },
    {
        "id": "u4-q10",
        "unit": 4,
        "topic_id": "intrusion-detection",
        "type": "true_false",
        "prompt": "Anomaly-based Intrusion Detection Systems (IDS) are capable of detecting previously unseen 'Zero-Day' attacks by flagging statistically significant deviations from a baseline profile.",
        "options": ["True", "False"],
        "correct_answer": "True",
        "explanation": "True. Unlike signature-based detection (which only catches known attack signatures), anomaly detection monitors behavioral baselines, allowing it to flag novel zero-day attacks, though at the cost of higher false-positive rates.",
        "difficulty": "intermediate"
    }
]

ALL_UNITS = {
    "unit-1.json": UNIT_1_QUESTIONS,
    "unit-2.json": UNIT_2_QUESTIONS,
    "unit-3.json": UNIT_3_QUESTIONS,
    "unit-4.json": UNIT_4_QUESTIONS,
}

for fname, questions in ALL_UNITS.items():
    fpath = os.path.join(QUESTIONS_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2)
    print(f"Wrote {len(questions)} rich questions to {fname}")

print("Successfully populated all 4 Unit question banks.")
