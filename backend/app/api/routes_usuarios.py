"""Rotas de gestão de usuários (restritas ao perfil coordenador)."""

import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_coordenador
from app.db.session import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import (
    UsuarioAtivoUpdate,
    UsuarioCreate,
    UsuarioListOut,
    UsuarioOut,
)
from app.services.usuario_service import usuario_service

router = APIRouter(prefix="/usuarios", tags=["Usuários (RBAC Coordenador)"])


@router.get("", response_model=UsuarioListOut)
def list_usuarios(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _coordenador: Usuario = Depends(require_coordenador),
    db: Session = Depends(get_db),
) -> UsuarioListOut:
    """Lista usuários cadastrados com paginação (somente coordenador)."""
    return usuario_service.list_usuarios(db=db, limit=limit, offset=offset)


@router.post("", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def create_usuario(
    payload: UsuarioCreate,
    _coordenador: Usuario = Depends(require_coordenador),
    db: Session = Depends(get_db),
) -> UsuarioOut:
    """Cria novo usuário analista ou coordenador (somente coordenador)."""
    return usuario_service.create_usuario(db=db, payload=payload)


@router.patch("/{id_usuario}/ativo", response_model=UsuarioOut)
def toggle_usuario_ativo(
    id_usuario: uuid.UUID,
    payload: UsuarioAtivoUpdate,
    coordenador: Usuario = Depends(require_coordenador),
    db: Session = Depends(get_db),
) -> UsuarioOut:
    """Ativa ou desativa logicamente um usuário (sem exclusão física)."""
    return usuario_service.set_ativo(
        db=db,
        id_usuario=id_usuario,
        ativo=payload.ativo,
        current_user=coordenador,
    )
