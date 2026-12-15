"""Local synthetic academic transport, not an operational recommendation contract."""

import logging

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.academic_prototype import record
from app.prepare_data import FIELDS, validate

router = APIRouter(tags=["academic"])
logger = logging.getLogger(__name__)

SNAPSHOT_SCHEMA = {
    "type": "object",
    "required": list(FIELDS),
    "additionalProperties": False,
    "properties": {
        table: {
            "type": "array",
            "items": {
                "type": "object",
                "required": list(fields),
                "additionalProperties": False,
                "properties": {
                    field: {"type": "integer" if field == "quantity" else "string"}
                    for field in fields
                },
            },
        }
        for table, fields in FIELDS.items()
    },
}


def failure(status: int, errors: list[str]) -> JSONResponse:
    return JSONResponse(status_code=status, content={"errors": errors})


@router.post(
    "/academic/prototype",
    response_class=JSONResponse,
    summary="Run the local nontrained academic exercise on a synthetic snapshot",
    responses={
        422: {"description": "Structural errors or invalid_json, no input values"},
        500: {"description": "academic_processing_failed, no internal details"},
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": SNAPSHOT_SCHEMA}},
        },
    },
)
async def academic_prototype(request: Request) -> JSONResponse:
    try:
        try:
            snapshot = await request.json()
        except (ValueError, UnicodeError):
            return failure(422, ["invalid_json"])
        errors = validate(snapshot)
        if errors:
            return failure(422, errors)
        return JSONResponse(content=record(snapshot))
    except Exception:
        # Record a fixed event without exception text, stack or request data.
        logger.exception("Academic processing failed", exc_info=False)
        return failure(500, ["academic_processing_failed"])
