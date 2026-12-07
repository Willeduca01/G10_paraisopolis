"""Dependências de autenticação JWT e autorização RBAC."""

import uuid
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.enums import PerfilUsuario
from app.models.usuario import Usuario
from app.repositories.usuario_repository import usuario_repository

_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """Valida token Bearer JWT e carrega o usuário ativo do banco."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Credenciais de autenticação ausentes.")

    payload = decode_access_token(credentials.credentials)
    sub = payload.get("sub")
    try:
        user_id = uuid.UUID(str(sub))
    except ValueError as exc:
        raise UnauthorizedError("Token de autenticação inválido.") from exc

    usuario = usuario_repository.get_by_id(db, user_id)
    if usuario is None or not usuario.ativo:
        raise UnauthorizedError("Usuário inativo ou não encontrado.")
    return usuario


def require_coordenador(
    current_user: Usuario = Depends(get_current_user),
) -> Usuario:
    """Restringe acesso exclusivamente a usuários com perfil coordenador."""
    if current_user.perfil != PerfilUsuario.COORDENADOR.value:
        raise ForbiddenError("Acesso restrito ao perfil coordenador.")
    return current_user
