from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

CompareModule = Literal["cpu_scheduling", "memory_allocation", "page_replacement", "disk_scheduling"]


class CompareRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    module: CompareModule
    algorithms: list[str] = Field(min_length=1)
    workload: dict[str, Any]
