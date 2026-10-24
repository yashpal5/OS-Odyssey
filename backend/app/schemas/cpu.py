from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..core.limits import CPU_MAX_ARRIVAL, CPU_MAX_BURST, CPU_MAX_PRIORITY, CPU_MAX_QUANTUM

CpuAlgorithm = Literal["fcfs", "sjf", "srtf", "round_robin", "priority", "priority_preemptive"]


class ProcessSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pid: Annotated[str, Field(min_length=1, max_length=16, pattern=r"^[A-Za-z0-9_\-]+$")]
    arrival_time: Annotated[int, Field(strict=True, ge=0, le=CPU_MAX_ARRIVAL)]
    burst_time: Annotated[int, Field(strict=True, gt=0, le=CPU_MAX_BURST)]
    priority: Annotated[int | None, Field(strict=True, ge=0, le=CPU_MAX_PRIORITY)] = None


class CpuWorkload(BaseModel):
    """A workload that can be shared across CPU algorithms for comparison."""

    model_config = ConfigDict(extra="forbid")

    processes: list[ProcessSpec] = Field(min_length=1)
    quantum: Annotated[int | None, Field(strict=True, gt=0, le=CPU_MAX_QUANTUM)] = None
    priority_order: Literal["lower_first", "higher_first"] = "lower_first"


class CpuScheduleRequest(CpuWorkload):
    algorithm: CpuAlgorithm
