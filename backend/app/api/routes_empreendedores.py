"""Rotas de empreendedores (RF01 e RF04)."""

import uuid
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.usuario import Usuario
from app.schemas.empreendedor import (
    EmpreendedorCreate,
    EmpreendedorListOut,
    EmpreendedorOut,
    EmpreendedorPerfilOut,
    EmpreendedorUpdate,
)
from app.services.empreendedor_service import empreendedor_service

router = APIRouter(prefix="/empreendedores", tags=["Empreendedores"])


@router.post("", response_model=EmpreendedorOut, status_code=status.HTTP_201_CREATED)
def create_empreendedor(
    payload: EmpreendedorCreate,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmpreendedorOut:
    """Cadastra empreendedor único após normalizar telefone e CPF/CNPJ (RF01)."""
    emp = empreendedor_service.create_empreendedor(db=db, payload=payload, commit=True)
    return EmpreendedorOut.model_validate(emp)


@router.get("", response_model=EmpreendedorListOut)
def list_empreendedores(
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmpreendedorListOut:
    """Busca empreendedores por nome (case-insensitive) ou WhatsApp sem máscara (RF04)."""
    return empreendedor_service.search(db=db, q=q, limit=limit, offset=offset)


@router.get("/{id_empreendedor}", response_model=EmpreendedorPerfilOut)
def get_empreendedor_perfil(
    id_empreendedor: uuid.UUID,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmpreendedorPerfilOut:
    """Retorna perfil completo, demandas e linha do tempo ordenada do mais recente ao mais antigo."""
    return empreendedor_service.get_perfil_consolidado(db=db, id_empreendedor=id_empreendedor)


@router.patch("/{id_empreendedor}", response_model=EmpreendedorOut)
def update_empreendedor(
    id_empreendedor: uuid.UUID,
    payload: EmpreendedorUpdate,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmpreendedorOut:
    """Atualiza dados cadastrais do empreendedor validando unicidade."""
    return empreendedor_service.update_empreendedor(
        db=db, id_empreendedor=id_empreendedor, payload=payload
    )


@router.delete("/{id_empreendedor}", status_code=status.HTTP_204_NO_CONTENT)
def delete_empreendedor(
    id_empreendedor: uuid.UUID,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Remove empreendedor apenas se não houver demandas vinculadas."""
    empreendedor_service.delete_empreendedor(db=db, id_empreendedor=id_empreendedor)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
