import platform
import shutil

from fastapi import APIRouter

from ... import __version__
from ...core.limits import SCHEMA_VERSION
from ...services.content import list_labs

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    is_linux = platform.system() == "Linux"
    return {
        "status": "ok",
        "version": __version__,
        "schema_version": SCHEMA_VERSION,
        "modules": {lab["id"]: lab["status"] for lab in list_labs()},
        "environment": {
            "platform": platform.system(),
            "python": platform.python_version(),
            "linux_lab_supported": is_linux and shutil.which("ps") is not None,
        },
    }
