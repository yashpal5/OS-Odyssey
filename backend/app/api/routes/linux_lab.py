from typing import Any
from fastapi import APIRouter, Body
from pydantic import BaseModel

from ...linux_lab import get_available_experiments, run_experiment
from ...linux_lab.virtual_env import get_or_create_session, reset_session
from ...schemas.linux_lab import LinuxExperimentDescriptor, LinuxRunResult

router = APIRouter(prefix="/experiments/linux", tags=["linux-lab"])


class TerminalExecRequest(BaseModel):
    session_id: str = "default"
    command: str


class TerminalExecResponse(BaseModel):
    stdout: str
    stderr: str
    exit_code: int
    cwd: str


class TerminalResetRequest(BaseModel):
    session_id: str = "default"


class TerminalResetResponse(BaseModel):
    message: str
    session_id: str
    cwd: str


@router.get("", response_model=list[LinuxExperimentDescriptor])
def list_experiments() -> list[LinuxExperimentDescriptor]:
    return get_available_experiments()


@router.post("/{experiment_id}/run", response_model=LinuxRunResult)
def execute_experiment(
    experiment_id: str,
    params: dict[str, Any] = Body(default_factory=dict),
) -> LinuxRunResult:
    return run_experiment(experiment_id, params)


@router.post("/terminal/exec", response_model=TerminalExecResponse)
def execute_terminal_command(req: TerminalExecRequest) -> TerminalExecResponse:
    session = get_or_create_session(req.session_id)
    result = session.execute_command_line(req.command)
    return TerminalExecResponse(
        stdout=result["stdout"],
        stderr=result["stderr"],
        exit_code=result["exit_code"],
        cwd=result["cwd"],
    )


@router.post("/terminal/reset", response_model=TerminalResetResponse)
def reset_terminal_session(req: TerminalResetRequest) -> TerminalResetResponse:
    session = reset_session(req.session_id)
    return TerminalResetResponse(
        message="Virtual environment reset to initial state.",
        session_id=session.session_id,
        cwd=session.cwd,
    )
