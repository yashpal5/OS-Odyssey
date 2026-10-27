from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..core.limits import (
    SYNC_MAX_BUFFER_SIZE,
    SYNC_MAX_ITERATIONS,
    SYNC_MAX_STEPS,
    SYNC_MAX_THREADS,
)

SyncScenario = Literal["race_condition", "mutex_counter", "bounded_buffer"]
ScheduleMode = Literal["preemptive", "cooperative", "custom"]


class SynchronizationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario: SyncScenario
    threads: Annotated[int, Field(ge=2, le=SYNC_MAX_THREADS)] = 2
    iterations: Annotated[int, Field(ge=1, le=SYNC_MAX_ITERATIONS)] = 2
    schedule_mode: ScheduleMode = "preemptive"
    custom_schedule: list[str] | None = Field(default=None, max_length=SYNC_MAX_STEPS)
    buffer_size: Annotated[int, Field(ge=1, le=SYNC_MAX_BUFFER_SIZE)] = 3
    invert_buffer_locks: bool = False
