from fastapi import APIRouter

from ...schemas.compare import CompareRequest
from ...schemas.cpu import CpuScheduleRequest
from ...schemas.deadlock import DeadlockDetectionRequest, DeadlockSafetyRequest
from ...schemas.disk import DiskScheduleRequest
from ...schemas.memory import MemoryAllocationRequest, PageReplacementRequest
from ...schemas.synchronization import SynchronizationRequest
from ...services import runner

router = APIRouter(prefix="/simulations", tags=["simulations"])


@router.post("/cpu-scheduling")
def cpu_scheduling(request: CpuScheduleRequest) -> dict:
    return runner.run_cpu(request, source="api")


@router.post("/memory-allocation")
def memory_allocation(request: MemoryAllocationRequest) -> dict:
    return runner.run_memory_allocation(request, source="api")


@router.post("/page-replacement")
def page_replacement(request: PageReplacementRequest) -> dict:
    return runner.run_page_replacement(request, source="api")


@router.post("/deadlock/safety")
def deadlock_safety(request: DeadlockSafetyRequest) -> dict:
    return runner.run_deadlock_safety(request, source="api")


@router.post("/deadlock/detection")
def deadlock_detection(request: DeadlockDetectionRequest) -> dict:
    return runner.run_deadlock_detection(request, source="api")


@router.post("/disk-scheduling")
def disk_scheduling(request: DiskScheduleRequest) -> dict:
    return runner.run_disk(request, source="api")


@router.post("/synchronization")
def synchronization(request: SynchronizationRequest) -> dict:
    return runner.run_synchronization(request, source="api")


@router.post("/compare")
def compare(request: CompareRequest) -> dict:
    return runner.compare(request, source="api")
