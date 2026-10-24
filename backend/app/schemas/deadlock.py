from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from ..core.limits import (
    DEADLOCK_MAX_INSTANCES,
    DEADLOCK_MAX_PROCESSES,
    DEADLOCK_MAX_RESOURCES,
)


class DeadlockSafetyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    process_ids: list[str] = Field(min_length=1, max_length=DEADLOCK_MAX_PROCESSES)
    resource_types: list[str] = Field(min_length=1, max_length=DEADLOCK_MAX_RESOURCES)
    available: list[Annotated[int, Field(ge=0, le=DEADLOCK_MAX_INSTANCES)]]
    allocation: list[list[Annotated[int, Field(ge=0, le=DEADLOCK_MAX_INSTANCES)]]]
    maximum: list[list[Annotated[int, Field(ge=0, le=DEADLOCK_MAX_INSTANCES)]]]


class DeadlockDetectionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    process_ids: list[str] = Field(min_length=1, max_length=DEADLOCK_MAX_PROCESSES)
    resource_types: list[str] = Field(min_length=1, max_length=DEADLOCK_MAX_RESOURCES)
    available: list[Annotated[int, Field(ge=0, le=DEADLOCK_MAX_INSTANCES)]]
    allocation: list[list[Annotated[int, Field(ge=0, le=DEADLOCK_MAX_INSTANCES)]]]
    request: list[list[Annotated[int, Field(ge=0, le=DEADLOCK_MAX_INSTANCES)]]]
