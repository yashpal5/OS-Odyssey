from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..core.limits import (
    MEM_MAX_BLOCKS,
    MEM_MAX_PROCESSES,
    MEM_MAX_SIZE,
    PAGE_MAX_FRAMES,
    PAGE_MAX_REFERENCES,
)

AllocationAlgorithm = Literal["first_fit", "best_fit", "worst_fit"]
PageAlgorithm = Literal["fifo", "lru", "optimal"]


class BlockSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    block_id: Annotated[str, Field(min_length=1, max_length=16, pattern=r"^[A-Za-z0-9_\-]+$")]
    size: Annotated[int, Field(strict=True, gt=0, le=MEM_MAX_SIZE)]


class MemoryProcessSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pid: Annotated[str, Field(min_length=1, max_length=16, pattern=r"^[A-Za-z0-9_\-]+$")]
    size: Annotated[int, Field(strict=True, gt=0, le=MEM_MAX_SIZE)]


class MemoryAllocationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    algorithm: AllocationAlgorithm
    blocks: list[BlockSpec] = Field(min_length=1, max_length=MEM_MAX_BLOCKS)
    processes: list[MemoryProcessSpec] = Field(min_length=1, max_length=MEM_MAX_PROCESSES)


class PageReplacementRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    algorithm: PageAlgorithm
    frame_count: Annotated[int, Field(strict=True, gt=0, le=PAGE_MAX_FRAMES)]
    reference_string: list[int | str] = Field(min_length=1, max_length=PAGE_MAX_REFERENCES)
