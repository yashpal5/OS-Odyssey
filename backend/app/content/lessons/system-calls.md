# System Calls

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Define what a system call is and explain why direct user-space hardware access is prohibited.
- Trace the exact mechanical sequence of events during a system call (User Mode $\rightarrow$ Kernel Mode $\rightarrow$ User Mode).
- Compare the three primary methods for passing parameters from user space to the OS kernel.
- Categorize system calls across Process Control, File Management, Device Management, Information Maintenance, and Communications.

## B. Introduction
User programs must perform input/output operations, allocate dynamic memory, and communicate across networks. However, allowing arbitrary user code to write directly to physical hard drives or network cards would destroy system security and data integrity. The **System Call Interface** serves as the authorized gateway, providing a controlled, API-level mechanism for user applications to request privileged kernel services.

## C. Formal Definition
> **System Call**: The programmatic interface through which a running application requests a service directly from the operating system kernel.
>
> **Trap / Software Interrupt**: A CPU mechanism initiated by software instruction that switches the CPU from user mode to kernel mode and transfers control to a pre-defined handler located in the kernel's Interrupt Vector Table (IVT).
>
> **Application Programming Interface (API)**: A set of standardized high-level library functions (such as POSIX API in UNIX/Linux or Win32 API in Windows) that wrap low-level system call instructions for application programmers.

## D. Explanation in Simple Language
Imagine you want to withdraw cash from a high-security bank vault:
1. You (User Application) are not permitted to walk into the vault and grab cash yourself.
2. Instead, you walk up to the teller window (API function, e.g., `read()` or `write()`).
3. You slide a withdrawal slip (system call parameters) under the bulletproof glass.
4. The teller passes your request through a secure drawer into the vault (Hardware Trap / Mode Switch).
5. The vault guard verifies your ID, checks your account ledger, and retrieves the cash (Kernel System Call Handler).
6. The cash and status receipt are handed back to you through the drawer, and you resume your shopping (Return to User Mode).

## E. Detailed Working: Step-by-Step System Call Traversal

```mermaid
sequenceDiagram
    autonumber
    actor User as User Application
    participant Lib as C Library (glibc API)
    participant Trap as Hardware Trap Interface
    participant Kernel as Kernel System Call Table
    participant Driver as Hardware Device Driver

    User->>Lib: Call printf("Hello World")
    Note over Lib: Formats string, calls write(1, buf, len)
    Lib->>Trap: Load syscall #1 (sys_write) into RAX, execute syscall instruction
    Note over Trap: Mode Bit changes 1 -> 0 (User -> Kernel)
    Trap->>Kernel: Jump to system_call handler via IVT
    Kernel->>Kernel: Look up entry in sys_call_table[RAX]
    Kernel->>Driver: Invoke tty_write() device handler
    Driver-->>Kernel: Return bytes written count
    Kernel->>Trap: Place return value into RAX register
    Note over Trap: Mode Bit changes 0 -> 1 (Kernel -> User)
    Trap-->>Lib: sysret / iret instruction
    Lib-->>User: Control returns to application
```

### Parameter Passing Mechanisms
When invoking a system call, the application must pass parameters (e.g., file descriptor, buffer pointer, byte length). Three main methods exist:
1. **CPU Registers**: Parameters are loaded directly into hardware registers (e.g., `RDI`, `RSI`, `RDX` in x86-64).
   - *Advantage*: Fastest method.
   - *Disadvantage*: Limited by the physical number of CPU registers.
2. **Block / Table in Memory**: Parameters are written into a contiguous memory block, and a pointer to the block's address is passed in a single register.
   - *Advantage*: Accommodates arbitrarily large or complex parameter lists.
   - *Used by*: Linux and Solaris when parameters exceed register limits.
3. **Stack**: Parameters are pushed onto the program call stack by the application and popped off by the operating system kernel.

## F. Categories of System Calls

| Category | Typical POSIX/Linux Calls | Typical Windows Calls | Purpose |
|---|---|---|---|
| **Process Control** | `fork()`, `execve()`, `exit()`, `wait()` | `CreateProcess()`, `ExitProcess()`, `WaitForSingleObject()` | Process creation, termination, loading, and synchronization. |
| **File Management** | `open()`, `read()`, `write()`, `close()`, `unlink()` | `CreateFile()`, `ReadFile()`, `WriteFile()`, `CloseHandle()` | Creating, reading, updating, and removing files and directories. |
| **Device Management** | `ioctl()`, `read()`, `write()` | `SetConsoleMode()`, `DeviceIoControl()` | Requesting exclusive device access, reading/writing controller buffers. |
| **Information Maintenance** | `getpid()`, `time()`, `alarm()` | `GetCurrentProcessId()`, `GetSystemTime()` | Retrieving system timestamps, process metadata, and resource statistics. |
| **Communications** | `pipe()`, `shmget()`, `socket()`, `connect()` | `CreatePipe()`, `CreateFileMapping()`, `MapViewOfFile()` | Inter-process message passing, network sockets, shared memory buffers. |
| **Protection** | `chmod()`, `chown()`, `umask()` | `SetSecurityInfo()`, `GetSecurityInfo()` | Managing file permissions and access control lists. |

## G. Real-Life Example
- When you use a video player like VLC to open a movie on a USB stick:
  1. VLC calls `open("/media/usb/movie.mp4", O_RDONLY)`.
  2. The kernel verifies the USB filesystem and allocates an open file descriptor.
  3. VLC repeatedly calls `read(fd, buffer, 4096)` to stream encoded video packets into RAM.

## H. Technical Example (x86-64 Assembly System Call)
Writing the character sequence `"OS
"` directly to stdout without using the C library:
```nasm
section .data
    msg db 'OS', 0x0A      ; 'OS' followed by newline
    len equ $ - msg

section .text
    global _start

_start:
    ; sys_write(int fd, const char *buf, size_t count)
    mov rax, 1             ; System call number for sys_write on Linux x86-64
    mov rdi, 1             ; File descriptor 1 = stdout
    mov rsi, msg           ; Pointer to buffer in memory
    mov rdx, len           ; Length of string in bytes
    syscall                ; Hardware trap to enter kernel mode

    ; sys_exit(int error_code)
    mov rax, 60            ; System call number for sys_exit
    xor rdi, rdi           ; Exit code 0
    syscall                ; Invoke exit
```

## I. University Exam Preparation

### Frequently Asked University Questions
1. *What is a system call? Explain the sequence of steps taken by hardware and OS when a system call is made.* [7 Marks]
2. *Describe the three methods used to pass parameters from a user process to the operating system kernel.* [5 Marks]
3. *Distinguish between a user-level library function (like `printf`) and a kernel system call (like `write`).* [4 Marks]

### Common Student Mistakes
- Confusing a library call with a system call: `printf()` is a C library function that formats text in user space; it only invokes the `write()` system call when its user-space buffer flushes.
- Believing system calls are slow because of disk access: Even if no disk I/O occurs (e.g., `getpid()`), a system call incurs CPU pipeline flushes, register saving, and privilege ring switching overhead.

## J. Quick Revision
- **Mode Switch**: Hardware switches mode bit $1 ightarrow 0$ on `syscall` and $0 ightarrow 1$ on `sysret`.
- **System Call Table**: An array of kernel function pointers indexed by system call number stored in the `RAX`/`EAX` register.
