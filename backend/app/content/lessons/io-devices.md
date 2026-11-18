# I/O Devices & Device Management

## A. Learning Objectives
- Classify I/O devices by data transfer mode (Block vs Character), access method (Sequential vs Random), and sharing mode (Dedicated vs Shared vs Virtual).
- Contrast the three fundamental I/O control mechanisms:
  1. **Programmed I/O (Polling / Busy-Waiting)**
  2. **Interrupt-Driven I/O**
  3. **Direct Memory Access (DMA)**
- Explain the role of Device Controllers and Device Drivers in abstracting diverse hardware interfaces.

## B. Device Classifications

```mermaid
flowchart TD
    IO["Operating System I/O Subsystem"] --> Block["Block Devices<br/>(Transfers fixed blocks, e.g., Disks, SSDs)"]
    IO --> Char["Character Devices<br/>(Byte streams, e.g., Keyboards, Mice, Serial)"]
    IO --> Net["Network Devices<br/>(Socket interfaces, packet-oriented)"]
```

1. **Dedicated Devices**: Allocated to only one process at a time until released (e.g., Plotter, Tape Drive).
2. **Shared Devices**: Multiple processes can interleave operations concurrently without interference (e.g., Hard Disk, SSD).
3. **Virtual Devices**: Dedicated devices converted into shared devices through spooling (e.g., Virtual Spooled Printer).

---

## C. The Three I/O Transfer Techniques

```mermaid
sequenceDiagram
    autonumber
    participant CPU
    participant Controller as Device Controller
    participant RAM as Main Memory (RAM)

    Note over CPU,Controller: 1. Programmed I/O (Busy Waiting)
    CPU->>Controller: Issue Command (Read Byte)
    loop While Busy Bit == 1
        CPU->>Controller: Poll Status Register (Wastes CPU Cycles!)
    end
    Controller->>CPU: Return Data Byte

    Note over CPU,Controller: 2. Interrupt-Driven I/O
    CPU->>Controller: Issue Command & Context Switch to Other Process
    Note over Controller: Device executes transfer asynchronously...
    Controller->>CPU: Raise Hardware Interrupt (IRQ)
    CPU->>CPU: Execute Interrupt Service Routine (ISR)

    Note over CPU,RAM: 3. Direct Memory Access (DMA)
    CPU->>Controller: Setup DMA (Source, Dest, Byte Count)
    Note over Controller,RAM: Controller transfers entire block directly to RAM!
    Controller->>RAM: DMA Block Transfer (No CPU intervention per byte)
    Controller->>CPU: Interrupt: "Entire Block Transfer Complete"
```

## D. Direct Memory Access (DMA) Architecture
For high-speed block devices (NVMe, SATA, Gigabit Ethernet), interrupting the CPU for every single byte causes intolerable interrupt overhead.
- **DMA Controller (DMAC)** takes control of the system memory bus ("cycle stealing").
- The CPU writes 4 parameters to the DMAC:
  1. Command (Read/Write).
  2. Device address.
  3. Memory buffer start address.
  4. Number of bytes to transfer.
- The DMAC transfers the entire block directly to/from RAM independently of the CPU.
- Exactly **one single interrupt** is delivered to the CPU when the full transfer finishes.

## E. Comparison Table: I/O Techniques

| Dimension | Programmed I/O | Interrupt-Driven I/O | Direct Memory Access (DMA) |
| :--- | :--- | :--- | :--- |
| **CPU Involvement** | 100% busy-waiting | Involved on every byte / word transfer | Involved only at start and end of block |
| **Data Rate** | Very slow | Moderate | Very high (bus bandwidth) |
| **Hardware Complexity** | Minimal | Requires Interrupt Controller | Requires DMA Controller hardware |
| **Typical Use Case** | Embedded sensor polling | Keyboard, serial ports | Hard drives, SSDs, NICs |
