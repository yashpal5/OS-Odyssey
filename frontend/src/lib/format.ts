// Process colours. Colour is never the only identifier: segments also carry text labels.
const PALETTE = ["#EF6B3A", "#2F63FF", "#1E8F5A", "#7B55E7", "#C2417A", "#0E7C86", "#B7791F", "#4B5563"];

export function colorFor(pid: string, order: string[]): string {
  const idx = order.indexOf(pid);
  return PALETTE[(idx >= 0 ? idx : 0) % PALETTE.length];
}

export function pct(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export function fmt(value: number, digits = 2): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(digits);
}

export function humanAlgorithm(id: string): string {
  return ALGORITHM_LABELS[id] ?? id;
}

export const ALGORITHM_LABELS: Record<string, string> = {
  fcfs: "FCFS",
  sjf: "SJF (non-preemptive)",
  srtf: "SRTF",
  round_robin: "Round Robin",
  priority: "Priority (non-preemptive)",
  priority_preemptive: "Priority (preemptive)",
  first_fit: "First Fit",
  best_fit: "Best Fit",
  worst_fit: "Worst Fit",
  fifo: "FIFO",
  lru: "LRU",
  optimal: "Optimal",
  bankers_safety: "Banker's Safety",
  deadlock_detection: "Deadlock Detection",
};
