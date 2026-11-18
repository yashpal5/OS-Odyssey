# Device Allocation & Control Unit Tables

## A. Learning Objectives
- Master how the operating system manages and allocates peripheral devices, control units, and communication channels.
- Trace the hierarchy of I/O structures: Device Table, Control Unit Table, Channel Table.
- Distinguish between Static and Dynamic Device Allocation policies and their relationship to system deadlocks.

## B. Device Allocation Hierarchy
To communicate with a hardware device, an operating system must establish an unobstructed data path across three architectural layers:

```mermaid
flowchart LR
    Dev["Peripheral Device<br/>(e.g., Disk Drive)"] --> CU["Device Control Unit<br/>(e.g., Disk Controller)"]
    CU --> Chan["I/O Channel / Bus<br/>(e.g., PCIe Bus / Channel)"]
    Chan --> RAM["System RAM / CPU"]
```

### OS Data Tables:
1. **Device Table (DCT - Device Control Table)**: One entry per physical device, storing device status (idle, busy), queue of waiting process requests, and pointer to its control unit.
2. **Control Unit Table (UCT - Unit Control Table)**: Tracks controller status and queue of devices waiting for that controller.
3. **Channel Table (CCT - Channel Control Table)**: Tracks state of multiplexer / selector channels connecting controllers to system bus.

---

## C. Allocation Strategies & Deadlock Hazards
1. **Static Allocation**:
   - The device is allocated exclusively to the process before execution begins and retained until the process completes.
   - **Advantage**: Simple, prevents deadlock during execution.
   - **Disadvantage**: Massive resource inefficiency; other processes are blocked even when the device is idle.
2. **Dynamic Allocation**:
   - Devices are allocated dynamically upon specific system call requests (`open()`, `ioctl()`) and released when closed.
   - **Advantage**: High device utilization.
   - **Disadvantage**: Introduces the risk of **Deadlock** (e.g., Process A holds Tape 1 and requests Tape 2, while Process B holds Tape 2 and requests Tape 1).
