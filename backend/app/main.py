"""FastAPI application entry point.

Run locally (binds to localhost only):
    uvicorn app.main:app --host 127.0.0.1 --port 8000
"""

from __future__ import annotations

import logging
import secrets

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import __version__
from .api.routes import api_router
from .core.errors import OdysseyError
from .core.errors import detail as make_detail

log = logging.getLogger("os_odyssey")

app = FastAPI(
    title="OS Odyssey API",
    version=__version__,
    description="Interactive Operating Systems Learning & Experimentation Laboratory",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def _error(status: int, code: str, message: str, details: list | None = None) -> JSONResponse:
    body: dict = {"code": code, "message": message}
    if details:
        body["details"] = details
    return JSONResponse(status_code=status, content={"error": body})


@app.exception_handler(OdysseyError)
async def odyssey_error_handler(_: Request, exc: OdysseyError) -> JSONResponse:
    return JSONResponse(status_code=exc.http_status, content=exc.to_dict())


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    details = []
    for err in exc.errors():
        loc = [str(p) for p in err.get("loc", ()) if p not in ("body", "query", "path")]
        details.append(make_detail(".".join(loc) or "body", err.get("type", "invalid")))
    first = exc.errors()[0] if exc.errors() else {}
    field = details[0]["field"] if details else "body"
    return _error(400, "INVALID_INPUT", f"{field}: {first.get('msg', 'invalid value')}", details)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    code = {404: "NOT_FOUND", 405: "INVALID_OPERATION"}.get(exc.status_code, "INVALID_INPUT")
    return _error(exc.status_code, code, str(exc.detail))


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    correlation_id = f"err_{secrets.token_hex(6)}"
    log.exception("Unhandled error %s", correlation_id, exc_info=exc)
    return _error(500, "INTERNAL_ERROR", f"Unexpected error. Correlation ID: {correlation_id}")


app.include_router(api_router)
