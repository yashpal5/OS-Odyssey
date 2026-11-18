# Page Size Considerations & Hardware Influences

## A. Learning Objectives
- Evaluate the trade-offs involved in choosing physical Page Size ($4\text{ KB}$, $2\text{ MB}$, $1\text{ GB}$).
- Analyze the impact of page size on internal fragmentation, page table size, I/O efficiency, and locality.
- Explain the role of **TLB Reach** and modern **Huge Pages**.

## B. Architectural Trade-offs in Page Size Selection

| Factor | Favors Small Page Size | Favors Large Page Size |
| :--- | :--- | :--- |
| **Internal Fragmentation** | **Small Pages**: On average, only $\frac{1}{2}$ page wasted per segment. | **Large Pages**: Large wasted padding on the last page. |
| **Page Table Overhead** | **Disadvantage**: Massive page tables required to map physical space. | **Large Pages**: Vastly smaller page tables, saving kernel memory. |
| **I/O Transfer Efficiency** | **Disadvantage**: Many disk seek overheads for tiny chunks. | **Large Pages**: High disk transfer throughput (seek time dominates). |
| **Locality of Reference** | **Small Pages**: Fine-grained matching of working sets without pulling irrelevant code. | **Disadvantage**: Pulls unreferenced data into memory, polluting frames. |
| **TLB Coverage** | **Disadvantage**: Standard 64-entry TLB covers only $64 \times 4\text{ KB} = 256\text{ KB}$. | **Large Pages**: 64 entries of $2\text{ MB}$ cover $128\text{ MB}$ of memory! |

## C. Mathematical Model: Optimal Page Size Calculation
Let:
- $s$: Average process size (bytes).
- $p$: Page size (bytes).
- $e$: Page table entry size (typically 4 to 8 bytes).

The total memory overhead per process is:
$$f(p) = \frac{s}{p} \times e + \frac{p}{2}$$
*(First term = Page Table Size; Second term = Average Internal Fragmentation)*

To find the minimum overhead, differentiate with respect to $p$ and set to 0:
$$f'(p) = -\frac{s \times e}{p^2} + \frac{1}{2} = 0 \implies p^2 = 2 s e \implies p = \sqrt{2 s e}$$

### Solved Example:
If average process size $s = 4\text{ MB} = 4,194,304\text{ bytes}$ and PTE size $e = 8\text{ bytes}$:
$$p = \sqrt{2 \times 4,194,304 \times 8} = \sqrt{67,108,864} = 8,192\text{ bytes} = 8\text{ KB}$$

## D. Modern Huge Pages & TLB Reach
- **TLB Reach**: Total amount of memory accessible directly through the TLB without incurring an extra memory walk:
  $$\text{TLB Reach} = \text{Number of TLB Entries} \times \text{Page Size}$$
- For database servers with 64 GB working sets, standard 4 KB pages cause massive TLB misses. Linux supports **Transparent Huge Pages (THP)** of 2 MB and 1 GB sizes, expanding TLB reach by $500\times$.
