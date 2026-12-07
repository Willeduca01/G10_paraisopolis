"""Agregador de roteadores da API REST."""

from fastapi import APIRouter

from app.api.routes_auth import router as auth_router
from app.api.routes_demandas import router as demandas_router
from app.api.routes_empreendedores import router as empreendedores_router
from app.api.routes_indicadores import router as indicadores_router
from app.api.routes_usuarios import router as usuarios_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(usuarios_router)
api_router.include_router(empreendedores_router)
api_router.include_router(demandas_router)
api_router.include_router(indicadores_router)
