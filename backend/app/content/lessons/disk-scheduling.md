# Disk Scheduling Algorithms

## A. Learning Objectives
- Formulate the primary mechanical components of Hard Disk Drives: platters, read/write heads, tracks, sectors, and cylinders.
- Dissect the three components of disk access latency: Seek Time, Rotational Latency, and Transfer Time.
- Master and trace the 6 classical disk scheduling algorithms:
  1. **FCFS (First-Come, First-Served)**
  2. **SSTF (Shortest Seek Time First)**
  3. **SCAN (Elevator Algorithm)**
  4. **C-SCAN (Circular SCAN)**
  5. **LOOK**
  6. **C-LOOK**
- Calculate total head movement (cylinders) and evaluate starvation risks.

## B. Magnetic Disk Geometry & Access Latency

```mermaid
flowchart TD
    Total["Total Disk Access Latency"] --> Seek["1. Seek Time<br/>(Arm moves head to correct cylinder)"]
    Total --> Rot["2. Rotational Latency<br/>(Platter spins sector under head)"]
    Total --> Trans["3. Transfer Time<br/>(Bits read/written from sector)"]
```

$$\text{Total Access Time} = \text{Seek Time} + \text{Rotational Latency} + \text{Transfer Time}$$
- **Seek Time** dominates magnetic disk performance (typically 3 ms to 10 ms).
- **Disk scheduling algorithms optimize seek time** by ordering pending cylinder requests.

---

## C. Comprehensive Worked Numerical Problem
> **Standard Exam Request Queue**:
> $$98, 183, 37, 122, 14, 124, 65, 67$$
> - Disk Range: Cylinders $0$ to $199$.
> - Initial Head Position: **Cylinder 53**.
> - For SCAN / C-SCAN / LOOK / C-LOOK: Moving **towards higher cylinders (upwards)**.
> Calculate Total Head Movement (in cylinders) for each algorithm.

### 1. FCFS (First-Come, First-Served)
Requests served in exact arrival order:
$53 \rightarrow 98 \rightarrow 183 \rightarrow 37 \rightarrow 122 \rightarrow 14 \rightarrow 124 \rightarrow 65 \rightarrow 67$

- $|98 - 53| = 45$
- $|183 - 98| = 85$
- $|37 - 183| = 146$
- $|122 - 37| = 85$
- $|14 - 122| = 108$
- $|124 - 14| = 110$
- $|65 - 124| = 59$
- $|67 - 65| = 2$
- **Total Head Movement**: $45 + 85 + 146 + 85 + 108 + 110 + 59 + 2 = \mathbf{640\text{ cylinders}}$.

---

### 2. SSTF (Shortest Seek Time First)
Picks the pending request closest to the current head position.
Queue: $14, 37, 65, 67, 98, 122, 124, 183$. Initial head: $53$.

1. From 53: closest is **65** ($|65 - 53| = 12$)
2. From 65: closest is **67** ($|67 - 65| = 2$)
3. From 67: closest is **37** ($|37 - 67| = 30$) [vs 98 which is 31 away]
4. From 37: closest is **14** ($|14 - 37| = 23$)
5. From 14: closest is **98** ($|98 - 14| = 84$)
6. From 98: closest is **122** ($|122 - 98| = 24$)
7. From 122: closest is **124** ($|124 - 122| = 2$)
8. From 124: closest is **183** ($|183 - 124| = 59$)

- **Total Head Movement**: $12 + 2 + 30 + 23 + 84 + 24 + 2 + 59 = \mathbf{236\text{ cylinders}}$.
- *Drawback*: Can cause **starvation** of distant cylinders if requests keep arriving nearby.

---

### 3. SCAN (Elevator Algorithm)
Head moves in one direction servicing requests until it hits the **end of the disk (199)**, then reverses direction.
Head moves UP: $53 \rightarrow 65 \rightarrow 67 \rightarrow 98 \rightarrow 122 \rightarrow 124 \rightarrow 183 \rightarrow \mathbf{199} \rightarrow 37 \rightarrow 14$.

$$\text{Total Movement} = (199 - 53) + (199 - 14) = 146 + 185 = \mathbf{331\text{ cylinders}}.$$

---

### 4. C-SCAN (Circular SCAN)
Moves in one direction to the end (199), immediately returns to the **opposite end (0)** without servicing requests on the return trip, then moves upwards.
Path: $53 \rightarrow 65 \rightarrow 67 \rightarrow 98 \rightarrow 122 \rightarrow 124 \rightarrow 183 \rightarrow \mathbf{199} \rightarrow \mathbf{0} \rightarrow 14 \rightarrow 37$.

$$\text{Total Movement} = (199 - 53) + (199 - 0) + (37 - 0) = 146 + 199 + 37 = \mathbf{382\text{ cylinders}}.$$

---

### 5. LOOK
Like SCAN, but the head **only travels as far as the final request** in each direction (does NOT travel to the physical disk boundary 199).
Highest request is 183; lowest request is 14.
Path: $53 \rightarrow 65 \rightarrow 67 \rightarrow 98 \rightarrow 122 \rightarrow 124 \rightarrow 183 \rightarrow 37 \rightarrow 14$.

$$\text{Total Movement} = (183 - 53) + (183 - 14) = 130 + 169 = \mathbf{299\text{ cylinders}}.$$

---

### 6. C-LOOK
Like C-SCAN, but only travels to the highest request (183), then wraps directly around to the lowest request (14) without servicing, and moves up to 37.
Path: $53 \rightarrow 65 \rightarrow 67 \rightarrow 98 \rightarrow 122 \rightarrow 124 \rightarrow 183 \rightarrow 14 \rightarrow 37$.

$$\text{Total Movement} = (183 - 53) + (183 - 14) + (37 - 14) = 130 + 169 + 23 = \mathbf{322\text{ cylinders}}.$$

---

## D. Comparative Summary Table

| Algorithm | Total Head Movement | Starvation Risk? | Key Characteristics |
| :--- | :---: | :---: | :--- |
| **FCFS** | 640 | No | Simple, fair, highly erratic movement |
| **SSTF** | 236 | **Yes** | Low seek time, but starves distant cylinders |
| **SCAN** | 331 | No | Fairer distribution, visits physical boundary |
| **C-SCAN** | 382 | No | Uniform waiting time across all cylinders |
| **LOOK** | 299 | No | Practical elevator, reverses at last request |
| **C-LOOK** | 322 | No | Circular elevator, skips boundary travel |
