"""FastAPI application entrypoint: app instance, CORS, exception handlers,
and the foundation-level root/health endpoints (TASK-001).

Business routers are registered under the /api/v1 prefix starting with
TASK-003 (auth), per design/api-design.md.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes import agent as agent_routes
from app.api.routes import articles as articles_routes
from app.api.routes import auth as auth_routes
from app.api.routes import categories as categories_routes
from app.api.routes import versions as versions_routes
from app.core.config import settings
from app.core.exceptions import (
    AppError,
    AuthenticationError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ValidationError,
)
from app.core.logging_config import configure_logging
from app.database.session import get_db

configure_logging()
logger = logging.getLogger(__name__)

APP_VERSION = "0.1.0"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    logger.info("startup_complete service=KnowFlow-AI version=%s", APP_VERSION)
    yield


app = FastAPI(title="KnowFlow AI", version=APP_VERSION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ALLOWED_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix="/api/v1")
app.include_router(categories_routes.router, prefix="/api/v1")
app.include_router(articles_routes.router, prefix="/api/v1")
app.include_router(versions_routes.router, prefix="/api/v1")
app.include_router(agent_routes.router, prefix="/api/v1")


def _error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code, content={"error": {"code": code, "message": message}}
    )


@app.exception_handler(AuthenticationError)
async def handle_authentication_error(request: Request, exc: AuthenticationError) -> JSONResponse:
    return _error_response(401, "UNAUTHENTICATED", exc.message)


@app.exception_handler(NotFoundError)
async def handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return _error_response(404, "NOT_FOUND", exc.message)


@app.exception_handler(ForbiddenError)
async def handle_forbidden(request: Request, exc: ForbiddenError) -> JSONResponse:
    return _error_response(403, "FORBIDDEN", exc.message)


@app.exception_handler(ConflictError)
async def handle_conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return _error_response(409, "CONFLICT", exc.message)


@app.exception_handler(ValidationError)
async def handle_validation_error(request: Request, exc: ValidationError) -> JSONResponse:
    return _error_response(400, "VALIDATION_ERROR", exc.message)


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return _error_response(400, "VALIDATION_ERROR", "Invalid request data.")


@app.exception_handler(AppError)
async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return _error_response(400, "APPLICATION_ERROR", exc.message)


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_exception path=%s", request.url.path)
    return _error_response(500, "INTERNAL_ERROR", "An unexpected error occurred.")


@app.get("/")
def read_root() -> dict:
    return {"service": "KnowFlow AI", "status": "ok"}


@app.get("/health")
def health_check(db: Annotated[Session, Depends(get_db)]) -> dict:
    try:
        db.execute(text("SELECT 1"))
        database_status = "connected"
    except Exception:
        logger.exception("health_check_database_failure")
        database_status = "unavailable"

    return {"status": "ok", "database": database_status, "version": app.version}
