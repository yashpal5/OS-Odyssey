# Cooperating Processes & Inter-Process Communication

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Differentiate between independent and cooperating processes.
- Identify the four primary reasons for enabling process cooperation.
- Formulate the Producer-Consumer problem using a shared buffer.
- Compare Shared Memory versus Message Passing models for Inter-Process Communication (IPC).

## B. Concepts & Formal Definitions
> **Independent Process**: A process that cannot affect or be affected by the execution of another process (shares no data).
>
> **Cooperating Process**: A process that can affect or be affected by other concurrent processes (shares data or state).
>
> **Producer-Consumer Problem**: A classic paradigm for cooperating processes where a producer process generates data items placed into a buffer, and a consumer process removes and consumes them asynchronously.

### Reasons for Process Cooperation
1. **Information Sharing**: Multiple users or applications accessing a shared database or file.
2. **Computation Speedup**: Dividing a large computation (e.g., matrix multiplication) into sub-tasks running in parallel on multicore hardware.
3. **Modularity**: Organizing system functions into cooperating micro-services or pipelined CLI processes (e.g., `cat access.log | grep 404 | wc -l`).
4. **Convenience**: Allowing users to edit, compile, and run code concurrently.

## C. Models of IPC: Shared Memory vs Message Passing

```mermaid
flowchart TD
    subgraph SharedMem["Shared Memory Model"]
        P1["Process A"] <-->|Direct Read/Write| Shm["Shared Memory Region in RAM"]
        P2["Process B"] <-->|Direct Read/Write| Shm
        style Shm fill:#ECFDF5,stroke:#10B981
    end

    subgraph MsgPassing["Message Passing Model"]
        P3["Process A"] -->|send(msg)| Kernel["Kernel Mailbox / Queue"]
        Kernel -->|recv(msg)| P4["Process B"]
        style Kernel fill:#FEE2E2,stroke:#EF4444
    end
```

| Feature | Shared Memory | Message Passing |
|---|---|---|
| **Mechanism** | Region of physical RAM mapped into the address spaces of both processes. | Messages sent and received via system calls (`msgsnd`, `msgrcv`, sockets). |
| **Kernel Involvement** | Only during initial setup; subsequent reads/writes occur at memory bus speed without kernel intervention. | Kernel is invoked for every single message transfer (system call overhead). |
| **Speed** | Maximum speed (hardware memory access). | Slower due to context switches and buffer copying. |
| **Synchronization** | Responsibility of application programmers (requires semaphores/mutexes). | Handled implicitly by the kernel message queue buffers. |
| **Distributed Systems** | Difficult across networks (requires Distributed Shared Memory). | Natural and robust across computer networks (network sockets). |

## D. The Bounded Buffer Problem (Producer-Consumer)
A shared circular array `buffer[BUFFER_SIZE]` with indices `in` and `out`:
- `in`: Points to the next free slot for the producer.
- `out`: Points to the next full slot for the consumer.
- Count condition: Buffer is empty when `in == out`. Buffer is full when `(in + 1) % BUFFER_SIZE == out`.
- Without synchronization, concurrent modification of a shared `count` variable leads to race conditions (addressed in Unit 2).
