# Protection, Access Matrix & Principle of Least Privilege

## A. Learning Objectives
- Distinguish between **Security** (defense against external attackers and intrusion) and **Protection** (internal mechanism controlling resource access by programs and users).
- Understand the **Principle of Least Privilege (PoLP)**.
- Formulate the **Access Matrix** model with Domains (Subjects), Objects, and Rights.
- Contrast the two real-world implementations of the Access Matrix:
  1. **Access Control Lists (ACLs)** (Object-centric)
  2. **Capability Lists (C-Lists)** (Domain-centric)

## B. Formal Definitions & Core Concepts
> **Protection**: A mechanism inside an operating system for controlling the access of programs, processes, or users to the resources defined by a computer system.

> **Principle of Least Privilege**: Programs, users, and systems should be granted only the minimum necessary privileges required to perform their designated tasks, for the shortest duration necessary.

## C. The Access Matrix Model

```mermaid
flowchart TD
    subgraph AM["Access Matrix Model"]
        Row["Domains (Rows): Users / Processes"]
        Col["Objects (Columns): Files, Devices, Memory Regions"]
        Cell["Matrix Entry: [Read, Write, Execute, Delete]"]
    end
```

| Domain / Subject | File 1 (`lab.c`) | File 2 (`grades.db`) | Printer 1 |
| :--- | :--- | :--- | :--- |
| **Domain 1 (Student)** | Read, Write | --- | Print |
| **Domain 2 (Professor)**| Read, Write, Execute | Read, Write | Print |
| **Domain 3 (Auditor)** | Read | Read | --- |

---

## D. Real-World Implementations: ACL vs Capability Lists
The full Access Matrix is vast and extremely sparse (99.9% of entries are empty). Storing it as a dense 2D array is completely impractical. Systems decompose it in one of two ways:

```mermaid
flowchart LR
    subgraph ACL["Access Control List (By Column / Object)"]
        FileObj["File: 'grades.db'"] --> ACL_List["ACL:<br/>- Student: None<br/>- Professor: Read, Write<br/>- Auditor: Read"]
    end

    subgraph CapList["Capability List (By Row / Subject)"]
        UserDomain["Domain: Professor"] --> Cap_List["Capability Ticket Ring:<br/>- [File 1: R/W/X]<br/>- [File 2: R/W]<br/>- [Printer 1: Print]"]
    end
```

### 1. Access Control Lists (ACLs - Decomposing by Column)
- Attached directly to each **Object**.
- When Domain $D$ attempts operation $O$ on Object $X$, the OS checks $X$'s ACL to see if $D$ is permitted.
- **Example**: UNIX permissions (`chmod 755 file`), Windows NTFS ACLs.
- **Advantage**: Easy to revoke permissions for a specific file or check who can access a given object.
- **Disadvantage**: Difficult to determine all objects accessible by a specific user.

### 2. Capability Lists (Decomposing by Row)
- Attached to each **Domain / Subject** as an unforgeable hardware or OS token/ticket.
- Possessing the capability grants immediate access to the object.
- **Advantage**: Fast localized checks; naturally supports fine-grained privilege delegation.
- **Disadvantage**: **Revocation is extremely difficult** (like trying to recall physical concert tickets once distributed).
