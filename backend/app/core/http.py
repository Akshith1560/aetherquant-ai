"""Public errors never include request bodies, query values or driver messages."""

from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException


class Problem(BaseModel):
    code: str
    message: str
    request_id: str
    details: list[str]


def problem(
    request: Request,
    status: int,
    code: str,
    message: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = Problem(
        code=code, message=message, request_id=request.state.request_id, details=[]
    )
    return JSONResponse(body.model_dump(), status_code=status, headers=headers)


def install(api: FastAPI) -> None:
    @api.middleware("http")
    async def identify(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request.state.request_id = uuid4().hex
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        if request.url.path.startswith("/api/v1/auth/") or response.status_code >= 400:
            response.headers["Cache-Control"] = "no-store"
        return response

    @api.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
        return problem(
            request, 422, "invalid_request", "Check the required fields and formats."
        )

    @api.exception_handler(SQLAlchemyError)
    async def storage(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        return problem(
            request, 503, "storage_unavailable", "Storage is temporarily unavailable."
        )

    @api.exception_handler(HTTPException)
    async def handled(request: Request, exc: HTTPException) -> JSONResponse:
        return problem(
            request,
            exc.status_code,
            f"http_{exc.status_code}",
            str(exc.detail),
            dict(exc.headers or {}),
        )
