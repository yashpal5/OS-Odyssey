import type {
  ApiErrorBody,
  CompareResult,
  CpuResult,
  CpuScheduleRequest,
  CpuWorkload,
  DeadlockDetectionRequest,
  DeadlockDetectionResult,
  DeadlockSafetyRequest,
  DeadlockSafetyResult,
  DiskResult,
  DiskScheduleRequest,
  ErrorDetail,
  Health,
  LinuxExperimentDescriptor,
  LinuxRunResult,
  MemoryAllocationRequest,
  MemoryAllocationResult,
  PageReplacementRequest,
  PageReplacementResult,
  QuizGradeResult,
  QuizQuestionOut,
  QuizSubmission,
  RunMeta,
  SyllabusOverview,
  SyncResult,
  SynchronizationRequest,
  TerminalExecResponse,
  TerminalResetResponse,
  TopicDetail,
} from "./types";

const BASE = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details: ErrorDetail[] = [],
  ) {
    super(message);
  }

  /** Map of field path -> issue, for inline form errors. */
  fieldErrors(prefix = ""): Record<string, string> {
    const out: Record<string, string> = {};
    for (const d of this.details) {
      const field = prefix && d.field.startsWith(prefix) ? d.field.slice(prefix.length) : d.field;
      out[field] ??= d.issue.replace(/_/g, " ");
    }
    return out;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(BASE + path, {
      ...init,
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    });
  } catch {
    throw new ApiError(
      0,
      "NETWORK_ERROR",
      "Cannot reach the OS Odyssey API. Please check your network connection or verify that the backend service is running."
    );
  }
  if (!res.ok) {
    let body: ApiErrorBody | undefined;
    try {
      body = (await res.json()) as ApiErrorBody;
    } catch {
      /* non-JSON error */
    }
    const err = body?.error;
    throw new ApiError(
      res.status,
      err?.code ?? "HTTP_ERROR",
      err?.message ?? `Request failed (${res.status})`,
      err?.details
    );
  }
  return (await res.json()) as T;
}

export const api = {
  health: () => request<Health>("/health"),
  syllabus: () => request<SyllabusOverview>("/syllabus"),
  topic: (id: string) => request<TopicDetail>(`/syllabus/${encodeURIComponent(id)}`),
  runCpu: (body: CpuScheduleRequest) =>
    request<CpuResult>("/simulations/cpu-scheduling", { method: "POST", body: JSON.stringify(body) }),
  runMemoryAllocation: (body: MemoryAllocationRequest) =>
    request<MemoryAllocationResult>("/simulations/memory-allocation", { method: "POST", body: JSON.stringify(body) }),
  runPageReplacement: (body: PageReplacementRequest) =>
    request<PageReplacementResult>("/simulations/page-replacement", { method: "POST", body: JSON.stringify(body) }),
  runDeadlockSafety: (body: DeadlockSafetyRequest) =>
    request<DeadlockSafetyResult>("/simulations/deadlock/safety", { method: "POST", body: JSON.stringify(body) }),
  runDeadlockDetection: (body: DeadlockDetectionRequest) =>
    request<DeadlockDetectionResult>("/simulations/deadlock/detection", { method: "POST", body: JSON.stringify(body) }),
  runDisk: (body: DiskScheduleRequest) =>
    request<DiskResult>("/simulations/disk-scheduling", { method: "POST", body: JSON.stringify(body) }),
  runSynchronization: (body: SynchronizationRequest) =>
    request<SyncResult>("/simulations/synchronization", { method: "POST", body: JSON.stringify(body) }),
  getQuizzes: (params?: { unit?: number; topic_id?: string; difficulty?: string; question_type?: string; limit?: number }) => {
    const q = new URLSearchParams();
    if (params?.unit) q.set("unit", String(params.unit));
    if (params?.topic_id) q.set("topic_id", params.topic_id);
    if (params?.difficulty) q.set("difficulty", params.difficulty);
    if (params?.question_type) q.set("question_type", params.question_type);
    if (params?.limit) q.set("limit", String(params.limit));
    const qs = q.toString();
    return request<QuizQuestionOut[]>(`/quizzes${qs ? `?${qs}` : ""}`);
  },
  gradeQuiz: (submissions: QuizSubmission[]) =>
    request<QuizGradeResult>("/quizzes/grade", { method: "POST", body: JSON.stringify({ submissions }) }),
  getLinuxExperiments: () =>
    request<LinuxExperimentDescriptor[]>("/experiments/linux"),
  runLinuxExperiment: (id: string, params: Record<string, unknown> = {}) =>
    request<LinuxRunResult>(`/experiments/linux/${encodeURIComponent(id)}/run`, {
      method: "POST",
      body: JSON.stringify(params),
    }),
  execTerminalCommand: (sessionId: string, command: string) =>
    request<TerminalExecResponse>("/experiments/linux/terminal/exec", {
      method: "POST",
      body: JSON.stringify({ session_id: sessionId, command }),
    }),
  resetTerminalSession: (sessionId: string) =>
    request<TerminalResetResponse>("/experiments/linux/terminal/reset", {
      method: "POST",
      body: JSON.stringify({ session_id: sessionId }),
    }),
  compare: (module: string, algorithms: string[], workload: Record<string, unknown>) =>
    request<CompareResult>("/simulations/compare", {
      method: "POST",
      body: JSON.stringify({ module, algorithms, workload }),
    }),
  compareCpu: (algorithms: string[], workload: CpuWorkload) =>
    request<CompareResult>("/simulations/compare", {
      method: "POST",
      body: JSON.stringify({ module: "cpu_scheduling", algorithms, workload }),
    }),
  recentRuns: (limit = 20) => request<{ runs: RunMeta[] }>(`/runs?limit=${limit}`),
  exportUrl: (runId: string, format: "json" | "csv") =>
    `${BASE}/runs/${encodeURIComponent(runId)}/export?format=${format}`,
};
