"""Rotas de autenticação e perfil da sessão atual."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.usuario import Usuario
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.usuario import UsuarioOut
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def _extract_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Autentica usuário e retorna token JWT válido por 60 minutos."""
    client_ip = _extract_client_ip(request)
    return auth_service.authenticate(
        db=db,
        email=payload.email,
        senha=payload.senha,
        client_ip=client_ip,
    )


@router.get("/me", response_model=UsuarioOut)
def read_me(current_user: Usuario = Depends(get_current_user)) -> UsuarioOut:
    """Retorna os dados do usuário autenticado no token atual."""
    return UsuarioOut.model_validate(current_user)
