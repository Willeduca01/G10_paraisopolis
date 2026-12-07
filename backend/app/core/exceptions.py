"""Exceções de domínio e manipuladores globais padronizados (sem vazamento de internals)."""

from typing import Any
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError


class AppError(Exception):
    """Exceção base da aplicação com payload JSON estruturado."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        code: str = "APP_ERROR",
        extra: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail
        self.code = code
        self.extra = extra or {}
        self.headers = headers


class UnauthorizedError(AppError):
    def __init__(self, detail: str = "Não autenticado.", code: str = "UNAUTHORIZED") -> None:
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, code=code)


class ForbiddenError(AppError):
    def __init__(
        self,
        detail: str = "Acesso negado para o perfil atual.",
        code: str = "FORBIDDEN",
    ) -> None:
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail, code=code)


class NotFoundError(AppError):
    def __init__(self, detail: str = "Registro não encontrado.", code: str = "NOT_FOUND") -> None:
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail, code=code)


class ConflictError(AppError):
    def __init__(
        self,
        detail: str,
        code: str = "CONFLICT",
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            code=code,
            extra=extra,
        )


class RateLimitError(AppError):
    def __init__(
        self,
        detail: str = "Muitas tentativas de login falhas. Tente novamente mais tarde.",
        retry_after: int = 900,
    ) -> None:
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            code="RATE_LIMIT_EXCEEDED",
            headers={"Retry-After": str(retry_after)},
        )


class BadRequestError(AppError):
    def __init__(self, detail: str, code: str = "BAD_REQUEST") -> None:
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail, code=code)


def _format_validation_errors(exc: RequestValidationError) -> list[dict[str, str]]:
    """Extrai erros de validação sem expor internals do framework."""
    formatted: list[dict[str, str]] = []
    for err in exc.errors():
        loc = ".".join(str(part) for part in err.get("loc", []) if part != "body")
        msg = str(err.get("msg", "Valor inválido."))
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, "):]
        formatted.append({"campo": loc or "geral", "mensagem": msg})
    return formatted


def register_exception_handlers(app: FastAPI) -> None:
    """Registra manipuladores globais de erro na instância FastAPI."""

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        payload: dict[str, Any] = {"detail": exc.detail, "code": exc.code, **exc.extra}
        return JSONResponse(status_code=exc.status_code, content=payload, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = _format_validation_errors(exc)
        first_msg = errors[0]["mensagem"] if errors else "Dados de entrada inválidos."
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": first_msg,
                "code": "VALIDATION_ERROR",
                "erros": errors,
            },
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(_request: Request, _exc: SQLAlchemyError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Erro ao processar operação no banco de dados.",
                "code": "DATABASE_ERROR",
            },
        )

    @app.exception_handler(Exception)
    async def generic_error_handler(_request: Request, _exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Erro interno do servidor.",
                "code": "INTERNAL_ERROR",
            },
        )
