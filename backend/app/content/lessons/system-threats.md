# System & Network Threats: Worms, Port Scans & Denial of Service

## A. Learning Objectives
- Formulate systemic security attacks: Worms, Port Scanning, Denial of Service (DoS), and Distributed Denial of Service (DDoS).
- Contrast the infection and propagation mechanisms of **Worms** versus **Viruses**.
- Analyze network amplification and botnet architectures.

## B. Viruses vs Worms Comparison Table

| Dimension | Computer Virus | Computer Worm |
| :--- | :--- | :--- |
| **Host Requirement** | Requires a host executable file to attach to | Standalone, self-contained executable program |
| **Human Intervention** | Requires user action (e.g., running infected program) | Self-propagating across network with **zero user action** |
| **Spread Mechanism** | File copying, email attachments, USB transfer | Exploits network daemon vulnerabilities automatically |
| **Propagation Speed** | Moderate (human speed) | Exponentially rapid (scans millions of IP addresses/sec) |
| **Historic Examples** | CIH, Melissa, ILOVEYOU | Morris Worm (1988), Code Red, WannaCry (2017) |

---

## C. Denial of Service (DoS) & Distributed DoS (DDoS)
A Denial of Service attack attempts to make a server, service, or network infrastructure unavailable to its intended legitimate users.

```mermaid
flowchart TD
    Attacker["Command & Control Server (Attacker)"] --> Bot1["Bot / Zombie 1 (Compromised IoT)"]
    Attacker --> Bot2["Bot / Zombie 2 (Compromised Server)"]
    Attacker --> Bot3["Bot / Zombie N (Compromised PC)"]
    Bot1 -->|Volumetric Traffic Flood| Target["Victim University Web Server (Crashes under overload)"]
    Bot2 -->|SYN Flood / DNS Amplification| Target
    Bot3 -->|HTTP Request Flood| Target
```

### Common Attack Vectors:
1. **SYN Flood**: Exploits the TCP 3-way handshake by sending thousands of SYN packets with spoofed source IPs without sending the final ACK. The victim server exhausts its TCP connection backlog queue.
2. **DNS / NTP Amplification**: Attacker sends small requests with the victim's spoofed source IP to publicly open DNS resolvers, which respond with massive multi-kilobyte responses flooding the victim's link.
3. **Application-Layer Floods (HTTP GET Floods)**: Thousands of bots issue resource-intensive database search queries, saturating CPU and database connections.
