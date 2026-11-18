# Intrusion Detection Systems (IDS) & Cryptographic Principles

## A. Learning Objectives
- Formulate the architecture and objectives of **Intrusion Detection Systems (IDS)** and **Intrusion Prevention Systems (IPS)**.
- Contrast **Signature-Based (Knowledge-Based) Detection** with **Anomaly-Based (Behavioral) Detection**.
- Analyze the operational trade-off between **False Positives** (Type I error) and **False Negatives** (Type II error).
- Distinguish between Host-based IDS (HIDS) and Network-based IDS (NIDS).

## B. Detection Methodologies

```mermaid
flowchart TD
    Traffic["Network Packets & System Logs"] --> Engine{"Detection Engine"}
    Engine -->|Matches known attack patterns| Sig["1. Signature-Based Detection<br/>- Fast, deterministic<br/>- Zero false positives on known attacks<br/>- Completely blind to Zero-Day exploits"]
    Engine -->|Deviates from baseline profile| Anom["2. Anomaly-Based Detection<br/>- Builds statistical baseline of normal activity<br/>- Flags statistical outliers<br/>- Can detect brand new Zero-Day attacks<br/>- Higher false alarm rate"]
```

---

## C. The False Positive vs False Negative Dilemma

```mermaid
flowchart LR
    subgraph Matrix["IDS Decision Matrix"]
        TP["True Positive: Real attack correctly alerted"]
        TN["True Negative: Normal traffic correctly ignored"]
        FP["False Positive (Type I): Normal traffic flagged as attack (Alarm fatigue)"]
        FN["False Negative (Type II): Real attack undetected (Catastrophic breach!)"]
    end
```

- In security operations, **False Negatives are fatal** (an attacker infiltrates the network completely unnoticed).
- However, if an IDS has too many **False Positives**, security analysts experience alert fatigue and begin ignoring all alarms. Tuning detection thresholds is an engineering balancing act.

## D. HIDS vs NIDS Architecture
1. **NIDS (Network Intrusion Detection System)**:
   - Positioned at network perimeter / switch SPAN mirror ports (e.g., Snort, Zeek).
   - Inspects packet headers, payload signatures, and port patterns across the entire network segment.
   - Limitation: Cannot inspect encrypted payloads (TLS/HTTPS traffic).
2. **HIDS (Host-Based Intrusion Detection System)**:
   - Installed locally on the target server/endpoint (e.g., OSSEC, auditd, Wazuh).
   - Monitors kernel system calls, file integrity checksums (`tripwire`), authentication logs (`/var/log/auth.log`), and privilege escalations.
   - Can inspect unencrypted operations directly at the system call boundary.
