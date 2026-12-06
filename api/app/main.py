"""FastAPI application. Health endpoints live under /api, outside /api/v1."""

from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db import get_session

app = FastAPI(title="Flying Club Booking API")


@app.get("/api/healthz")
def healthz() -> dict[str, str]:
    """Liveness. Must not touch the database (spec §11)."""
    return {"status": "ok"}


@app.get("/api/readyz", response_model=None)
def readyz(session: Annotated[Session, Depends(get_session)]) -> dict[str, str] | JSONResponse:
    """Readiness: checks the database only.

    The spec also requires an SMTP check and origin verification (§11). Neither
    exists yet, so this endpoint is unauthenticated and MUST NOT be deployed
    until the origin check is added.
    """
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ok"}
