# Program Threats: Viruses, Worms, Trojans & Buffer Overflows

## A. Learning Objectives
- Classify major software security threats: Trojan Horses, Trap Doors (Backdoors), Logic Bombs, Viruses, and Worms.
- Formulate the precise architectural anatomy of a **Stack Buffer Overflow** attack.
- Understand modern OS mitigations: **Stack Canaries**, **Address Space Layout Randomization (ASLR)**, and **Non-Executable Stacks ($W \oplus X$)**.

## B. Classification of Program Threats

```mermaid
flowchart TD
    Threats["Program Security Threats"] --> Trojan["Trojan Horse<br/>Disguised as useful tool, carries malicious payload"]
    Threats --> Trap["Trap Door / Backdoor<br/>Undocumented bypass left by developer"]
    Threats --> Logic["Logic Bomb<br/>Executes malicious action when condition is met"]
    Threats --> Buffer["Stack Buffer Overflow<br/>Overwrites return address on call stack"]
    Threats --> Virus["Computer Virus<br/>Self-replicating code attached to host files"]
```

---

## C. Deep Dive: Stack Buffer Overflow Anatomy
In C and C++, functions that do not perform strict array bounds checking (such as `strcpy()`, `gets()`, `sprintf()`) are vulnerable to buffer overflows.

```mermaid
flowchart TD
    subgraph NormalStack["Normal Stack Frame"]
        Local["Local Array Buffer: char buf[64]"]
        SavedFP["Saved Frame Pointer (EBP / RBP)"]
        RetAddr["Saved Return Address (Points back to caller)"]
        Params["Function Arguments"]
    end

    subgraph OverflowStack["Corrupted Stack during Exploit"]
        AttackData["Attacker Shellcode Payload (64 bytes)"]
        AttackFP["Overwritten Junk EBP (8 bytes)"]
        TargetAddr["Target Address: Points to Shellcode / ROP Gadget!"]
    end
```

### Exploit Sequence:
1. Function `foo()` allocates a 64-byte stack buffer.
2. An attacker inputs 80 bytes of carefully crafted binary data.
3. The excess bytes overflow past `buf`, smash the saved Frame Pointer, and overwrite the **Saved Return Address**.
4. When `foo()` executes `RET`, the CPU does not return to the caller; instead, the instruction pointer (`RIP`) jumps directly into the attacker's shellcode with full process privileges!

### Modern Operating System Mitigations:
1. **Stack Canaries**: Compiler inserts a random secret value before the return address. Before returning, the function verifies the canary is untouched; if altered, it immediately halts (`__stack_chk_fail`).
2. **$W \oplus X$ (Write XOR Execute / NX Bit)**: Hardware MMU bit marks memory pages as either writable OR executable, but never both. Stack memory cannot execute code.
3. **ASLR (Address Space Layout Randomization)**: The OS randomizes base addresses of stack, heap, and libraries on every program execution, preventing attackers from predicting hardcoded memory addresses.
