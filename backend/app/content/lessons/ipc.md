# Inter-Process Communication (IPC)

**Unit 2: Concurrency, Deadlocks & Memory Management**

## A. Learning Objectives
- Understand the necessity for Inter-Process Communication among cooperating processes.
- Analyze the two primary IPC models: Shared Memory vs Message Passing.
- Differentiate direct vs indirect message passing and blocking vs non-blocking synchronization.
- Implement Unix pipes, FIFOs, and shared memory segments.

## B. Core Concepts & Definitions
> **Inter-Process Communication (IPC)**: Mechanisms provided by the operating system that allow processes to communicate and synchronize their actions without sharing a common physical address space.
>
> **Direct Communication**: Each process that wants to communicate must explicitly name the recipient or sender (e.g., `send(P, message)`, `receive(Q, message)`).
>
> **Indirect Communication**: Messages are sent to and received from shared mailboxes or ports (e.g., `send(mailbox_A, message)`, `receive(mailbox_A, message)`).

## C. Synchronization Properties of Message Passing
1. **Blocking Send**: The sending process is blocked until the message is received by the receiving process or the mailbox.
2. **Non-blocking Send**: The sending process sends the message and immediately resumes operation.
3. **Blocking Receive**: The receiver blocks until a message is available.
4. **Non-blocking Receive**: The receiver retrieves either a valid message or an empty status flag immediately.
- When both send and receive are blocking, it is known as a **Rendezvous**.

## D. Buffering Capacities
- **Zero Capacity**: The queue has maximum length 0. The sender must wait until the receiver is ready (rendezvous).
- **Bounded Capacity**: The queue has finite length $N$. If the queue is full, the sender blocks.
- **Unbounded Capacity**: The queue has infinite length. The sender never blocks.
