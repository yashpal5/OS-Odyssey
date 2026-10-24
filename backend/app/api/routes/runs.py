from typing import Literal

from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse

from ...services import exports
from ...services.history import store

router = APIRouter(prefix="/runs", tags=["runs"])


@router.get("")
def recent_runs(limit: int = Query(50, ge=1, le=200)) -> dict:
    return {"runs": store.recent(limit)}


@router.get("/{run_id}")
def get_run(run_id: str) -> dict:
    return store.get(run_id)


@router.get("/{run_id}/export")
def export_run(run_id: str, format: Literal["json", "csv"] = "json") -> PlainTextResponse:
    result = store.get(run_id)
    if format == "csv":
        body, media = exports.to_csv(result), "text/csv"
    else:
        body, media = exports.to_json(result), "application/json"
    filename = f"{result['module']}_{result['algorithm']}_{run_id}.{format}"
    return PlainTextResponse(
        body, media_type=media, headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
