from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

LinuxExperimentId = Literal[
    "process_tree",
    "memory_stats",
    "cpu_info",
    "file_descriptors",
    "disk_usage",
    "permissions_security",
    "system_kernel",
]


class LinuxRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    experiment_id: LinuxExperimentId
    params: dict[str, Any] = Field(default_factory=dict)


class LinuxExperimentDescriptor(BaseModel):
    id: LinuxExperimentId
    name: str
    description: str
    category: str
    command_mimicked: str
    supported_params: list[str]


class LinuxRunResult(BaseModel):
    experiment_id: LinuxExperimentId
    command_name: str
    args: list[str]
    stdout: str
    exit_code: int
    execution_time_ms: float
    parsed_data: dict[str, Any]
    notes: list[str]
