from typing import Any
from fastapi import APIRouter, Body

from ...linux_lab import get_available_experiments, run_experiment
from ...schemas.linux_lab import LinuxExperimentDescriptor, LinuxRunResult

router = APIRouter(prefix="/experiments/linux", tags=["linux-lab"])


@router.get("", response_model=list[LinuxExperimentDescriptor])
def list_experiments() -> list[LinuxExperimentDescriptor]:
    return get_available_experiments()


@router.post("/{experiment_id}/run", response_model=LinuxRunResult)
def execute_experiment(
    experiment_id: str,
    params: dict[str, Any] = Body(default_factory=dict),
) -> LinuxRunResult:
    return run_experiment(experiment_id, params)
