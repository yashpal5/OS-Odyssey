from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..core.limits import (
    DISK_MAX_REQUESTS,
    DISK_MAX_TRACK,
    DISK_MIN_TRACK,
)

DiskAlgorithm = Literal["fcfs", "sstf", "scan", "c_scan", "look", "c_look"]
DiskDirection = Literal["up", "down"]


class DiskScheduleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    algorithm: DiskAlgorithm
    head: Annotated[int, Field(ge=DISK_MIN_TRACK, le=DISK_MAX_TRACK)]
    requests: list[Annotated[int, Field(ge=DISK_MIN_TRACK, le=DISK_MAX_TRACK)]] = Field(
        min_length=1, max_length=DISK_MAX_REQUESTS
    )
    disk_min: Annotated[int, Field(ge=DISK_MIN_TRACK, le=DISK_MAX_TRACK)] = 0
    disk_max: Annotated[int, Field(ge=DISK_MIN_TRACK, le=DISK_MAX_TRACK)] = 199
    direction: DiskDirection | None = None
    count_wraparound: bool = True
