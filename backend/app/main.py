"""Ponto de entrada FastAPI com CORS restrito, GZip, headers OWASP e handlers de erro."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.middleware import SecurityHeadersMiddleware


def create_app() -> FastAPI:
    """Cria e configura a aplicação FastAPI."""
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="API REST para gestão e rastreabilidade de demandas do G10 Favelas.",
    )

    application.add_middleware(SecurityHeadersMiddleware)
    application.add_middleware(GZipMiddleware, minimum_size=500)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    register_exception_handlers(application)
    application.include_router(api_router)

    @application.get("/health", tags=["Saúde"])
    def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()
