// Mirrors backend contracts (API spec §2, §4). Keep in sync with backend/app/schemas.

export type CpuAlgorithm =
  | "fcfs"
  | "sjf"
  | "srtf"
  | "round_robin"
  | "priority"
  | "priority_preemptive";

export type PriorityOrder = "lower_first" | "higher_first";

export interface ProcessSpec {
  pid: string;
  arrival_time: number;
  burst_time: number;
  priority?: number | null;
}

export interface CpuWorkload {
  processes: ProcessSpec[];
  quantum?: number | null;
  priority_order?: PriorityOrder;
}

export interface CpuScheduleRequest extends CpuWorkload {
  algorithm: CpuAlgorithm;
}

export interface SimulationEvent {
  seq: number;
  time: number | null;
  type: string;
  entity_id: string | null;
  message: string;
  payload: Record<string, unknown> & {
    ready_queue?: string[];
    transition?: { from: string; to: string };
    reason?: string;
  };
}

export interface GanttSegment {
  pid: string | null;
  start: number;
  end: number;
  idle: boolean;
}

export interface CpuProcessMetrics {
  pid: string;
  arrival_time: number;
  burst_time: number;
  priority: number | null;
  first_start: number;
  completion_time: number;
  turnaround_time: number;
  waiting_time: number;
  response_time: number;
}

export interface CpuMetrics {
  averages: { turnaround_time: number; waiting_time: number; response_time: number };
  per_process: CpuProcessMetrics[];
  start_time: number;
  end_time: number;
  makespan: number;
  busy_time: number;
  idle_time: number;
  cpu_utilization: number;
  throughput: number;
  context_switches: number;
  preemptions: number;
}

export interface SimulationResult<M = Record<string, unknown>, F = Record<string, unknown>> {
  schema_version: string;
  run_id: string;
  module: string;
  algorithm: string;
  input_summary: Record<string, unknown>;
  events: SimulationEvent[];
  metrics: M;
  final_state: F;
  warnings: string[];
  notes: string[];
}

export type CpuResult = SimulationResult<
  CpuMetrics,
  { gantt: GanttSegment[]; completion_order: string[]; end_time: number }
>;

// ---------------------------------------------------------------- Memory Allocation

export type AllocationAlgorithm = "first_fit" | "best_fit" | "worst_fit";

export interface BlockSpec {
  block_id: string;
  size: number;
}

export interface MemoryProcessSpec {
  pid: string;
  size: number;
}

export interface MemoryAllocationRequest {
  algorithm: AllocationAlgorithm;
  blocks: BlockSpec[];
  processes: MemoryProcessSpec[];
}

export interface BlockState {
  block_id: string;
  initial_size: number;
  remaining_size: number;
  allocations: { pid: string; size: number }[];
}

export interface MemoryAssignment {
  pid: string;
  process_size: number;
  allocated: boolean;
  block_id: string | null;
  remaining_block_size: number | null;
}

export interface MemoryAllocationMetrics {
  total_memory: number;
  total_allocated: number;
  total_free: number;
  memory_utilization: number;
  processes_requested: number;
  processes_allocated: number;
  processes_failed: number;
  allocation_success_rate: number;
  external_fragmentation: number;
  unallocated_processes: string[];
}

export type MemoryAllocationResult = SimulationResult<
  MemoryAllocationMetrics,
  { blocks: BlockState[]; assignments: MemoryAssignment[] }
>;

// ---------------------------------------------------------------- Page Replacement

export type PageAlgorithm = "fifo" | "lru" | "optimal";

export interface PageReplacementRequest {
  algorithm: PageAlgorithm;
  frame_count: number;
  reference_string: (number | string)[];
}

export interface PagingStep {
  step: number;
  page: string;
  status: "HIT" | "FAULT";
  victim: string | null;
  frames: string[];
}

export interface PageReplacementMetrics {
  reference_count: number;
  frame_count: number;
  page_faults: number;
  page_hits: number;
  fault_rate: number;
  hit_rate: number;
  final_frames: string[];
}

export type PageReplacementResult = SimulationResult<
  PageReplacementMetrics,
  { steps: PagingStep[]; final_frames: string[] }
>;

// ---------------------------------------------------------------- Deadlock Management

export interface DeadlockSafetyRequest {
  process_ids: string[];
  resource_types: string[];
  available: number[];
  allocation: number[][];
  maximum: number[][];
}

export interface DeadlockDetectionRequest {
  process_ids: string[];
  resource_types: string[];
  available: number[];
  allocation: number[][];
  request: number[][];
}

export interface DeadlockStep {
  step: number;
  pid: string;
  need?: number[];
  request?: number[];
  work_before: number[];
  allocation: number[];
  work_after: number[];
  finish_status: boolean[];
}

export interface DeadlockSafetyMetrics {
  is_safe: boolean;
  safe_sequence: string[];
  unfinished_processes: string[];
  process_count: number;
  resource_count: number;
  initial_available: number[];
  final_work: number[];
}

export interface DeadlockDetectionMetrics {
  is_deadlocked: boolean;
  deadlocked_processes: string[];
  deadlocked_count: number;
  initial_available: number[];
  final_work: number[];
}

export type DeadlockSafetyResult = SimulationResult<
  DeadlockSafetyMetrics,
  {
    is_safe: boolean;
    safe_sequence: string[];
    step_trace: DeadlockStep[];
    need_matrix: number[][];
    final_work: number[];
    finish_vector: boolean[];
  }
>;

export type DeadlockDetectionResult = SimulationResult<
  DeadlockDetectionMetrics,
  {
    is_deadlocked: boolean;
    deadlocked_processes: string[];
    step_trace: DeadlockStep[];
    final_work: number[];
    finish_vector: boolean[];
  }
>;

// ---------------------------------------------------------------- Comparison & Commons

export interface CompareMetricDef {
  key: string;
  label: string;
  lower_is_better: boolean;
}

export interface CompareResult {
  schema_version: string;
  comparison_id: string;
  module: string;
  algorithms: string[];
  workload: Record<string, unknown>;
  metrics: CompareMetricDef[];
  table: Array<Record<string, number | string> & { algorithm: string; label: string; run_id: string }>;
  observations: string[];
  results: SimulationResult[];
}

export interface ErrorDetail {
  field: string;
  issue: string;
}

export interface ApiErrorBody {
  error: { code: string; message: string; details?: ErrorDetail[] };
}

export type Coverage = "interactive_lab" | "guided";

export interface Lab {
  id: string;
  title: string;
  unit: number;
  status: "available" | "planned";
  milestone: string;
  priority: string;
  route: string;
  summary: string;
}

export interface TopicSummary {
  id: string;
  title: string;
  coverage: Coverage;
  summary: string;
  lab_id: string | null;
  lab_status: Lab["status"] | null;
}

export interface CoverageCounts {
  topics: number;
  interactive_lab: number;
  guided: number;
  labs_available: number;
}

export interface Unit {
  id: string;
  number: number;
  title: string;
  summary: string;
  coverage: CoverageCounts;
  topics: TopicSummary[];
}

export interface SyllabusOverview {
  schema_version: string;
  content_status: string;
  coverage: CoverageCounts;
  labs: Lab[];
  units: Unit[];
}

export interface TopicDetail {
  id: string;
  title: string;
  unit: number;
  unit_title: string;
  coverage: Coverage;
  summary: string;
  objectives: string[];
  key_points: string[];
  related: { id: string; title: string }[];
  lab: Lab | null;
}

export interface Health {
  status: string;
  version: string;
  schema_version: string;
  modules: Record<string, string>;
  environment: { platform: string; python: string; linux_lab_supported: boolean };
}

export interface RunMeta {
  timestamp: string;
  run_id: string;
  module: string;
  algorithm: string;
  input_summary: Record<string, unknown>;
  status: string;
  elapsed_ms: number;
  source: string;
}
