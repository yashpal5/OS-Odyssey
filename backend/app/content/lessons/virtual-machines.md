# Virtual Machines

**Unit 1: Foundations, Processes & CPU Scheduling**

## A. Learning Objectives
- Define virtualization and explain how virtual machines abstract hardware resources.
- Compare Type 1 (Bare-Metal) and Type 2 (Hosted) Hypervisors.
- Understand CPU virtualization techniques: Trap-and-Emulate, Binary Translation, and Hardware-Assisted Virtualization (Intel VT-x / AMD-V).
- Contrast Virtual Machines with OS-level Containers (Docker).

## B. Core Concepts & Definitions
> **Virtual Machine (VM)**: A software emulation of a complete physical computer system that executes an entire guest operating system independently on simulated hardware.
>
> **Hypervisor (Virtual Machine Monitor / VMM)**: The software layer that creates, runs, and multiplexes physical hardware among multiple guest virtual machines.

### Hypervisor Architectures
1. **Type 1 Hypervisor (Bare-Metal)**:
   - Runs directly on the underlying server hardware with no intermediate host operating system.
   - High performance, minimal latency, used in enterprise data centers.
   - *Examples*: VMware ESXi, Microsoft Hyper-V, KVM, Xen.
2. **Type 2 Hypervisor (Hosted)**:
   - Runs as an application on top of an existing host operating system.
   - Easier setup for desktop users; slight performance overhead because hardware calls pass through the host OS.
   - *Examples*: Oracle VirtualBox, VMware Workstation.

```mermaid
flowchart TD
    subgraph Type1["Type 1: Bare-Metal Hypervisor"]
        VM1A["Guest OS (Linux)"] --> Hyp1["Hypervisor (ESXi / KVM)"]
        VM1B["Guest OS (Windows)"] --> Hyp1
        Hyp1 --> HW1["Server Hardware"]
        style Hyp1 fill:#ECFDF5,stroke:#10B981
    end

    subgraph Type2["Type 2: Hosted Hypervisor"]
        VM2A["Guest OS (Linux)"] --> Hyp2["Hypervisor App (VirtualBox)"]
        Hyp2 --> HostOS["Host OS (Windows / macOS)"]
        HostOS --> HW2["PC Hardware"]
        style Hyp2 fill:#EFF6FF,stroke:#2563EB
        style HostOS fill:#FFFBEB,stroke:#F59E0B
    end
```

## C. Containers vs Virtual Machines

| Feature | Virtual Machine (VM) | Container (e.g., Docker) |
|---|---|---|
| **Virtualization Level** | Full Hardware Abstraction | Operating System Kernel Abstraction |
| **Guest OS** | Each VM runs its own full guest OS kernel | Containers share the single host OS kernel |
| **Startup Time** | Minutes (boots complete OS) | Milliseconds to seconds (launches isolated process) |
| **Storage / Memory** | Gigabytes per VM | Megabytes per container |
| **Isolation** | Strong hardware isolation via hypervisor | Process isolation via kernel namespaces & cgroups |

## D. Exam Preparation
- **Key Concept**: *Trap-and-Emulate*. When a guest OS executes a privileged instruction (like disabling interrupts), the physical CPU triggers a hardware trap into the hypervisor, which emulates the effect for that guest without modifying real host hardware.
