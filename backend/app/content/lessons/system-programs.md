# System Programs

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Differentiate between application programs, system programs, and the operating system kernel.
- Categorize system programs into file management, status information, programming language support, and background services.
- Understand the role of daemons and system services in modern operating systems.

## B. Introduction & Definition
> **System Programs**: A collection of utility software provided with an operating system that serves as a convenient interface between user applications and low-level system calls.

While the kernel is the core code residing permanently in memory, the majority of the user's view of an operating system is defined by its system programs (e.g., shells, compilers, file copy utilities, and background daemons).

## C. System Program Categories
1. **File Manipulation**: Programs to create, delete, copy, rename, print, and list files and directories (`ls`, `cp`, `mv`, `rm`, `cat`).
2. **Status Information**: Tools that report system metrics such as date, time, available memory, disk usage, and process status (`date`, `ps`, `top`, `df`, `free`).
3. **File Modification**: Text editors and stream modifiers used to alter file contents (`nano`, `vim`, `sed`, `grep`).
4. **Programming Language Support**: Compilers, assemblers, linkers, debuggers, and interpreters (`gcc`, `gdb`, `python`, `as`).
5. **Program Loading & Execution**: Loaders, dynamic linkers, and shell environments that load binary executables into RAM.
6. **Communications**: Tools for establishing network connections, sending messages, and transferring files (`ssh`, `scp`, `ping`, `curl`).
7. **Background Services (Daemons)**: Systems programs launched at boot time that run continuously in the background to handle tasks such as network time synchronization (`chronyd`), printer queues (`cupsd`), and task scheduling (`cron`).

```mermaid
flowchart TD
    User["User / Developer"] --> App["Application Programs (Web Browser, Games)"]
    User --> SysProg["System Programs (Shell, Compiler, File Utilities)"]
    App --> API["API / System Call Interface"]
    SysProg --> API
    API --> Kernel["OS Kernel (Ring 0)"]
    Kernel --> HW["Hardware"]
    style SysProg fill:#EFF6FF,stroke:#2563EB
    style Kernel fill:#FEE2E2,stroke:#EF4444
```

## D. Exam Preparation
- **Question**: *What are system programs? How do they differ from system calls?*
  - **Answer**: System calls are the low-level functions inside the kernel invoked via hardware traps; system programs are user-level utility executables (`/bin/ls`, `/usr/bin/gcc`) that invoke one or more system calls to accomplish practical tasks for users.
