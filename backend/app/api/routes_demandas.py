"""Rotas de demandas e histórico de status (RF02 e RF03)."""

import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.enums import CategoriaDemanda, StatusDemanda
from app.models.usuario import Usuario
from app.schemas.demanda import (
    DemandaCompletaCreate,
    DemandaCompletaOut,
    DemandaCreate,
    DemandaDetailOut,
    DemandaListOut,
    DemandaStatusUpdate,
)
from app.services.demanda_service import demanda_service

router = APIRouter(prefix="/demandas", tags=["Demandas"])


@router.post("", response_model=DemandaDetailOut, status_code=status.HTTP_201_CREATED)
def create_demanda(
    payload: DemandaCreate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemandaDetailOut:
    """Registra demanda para empreendedor existente com histórico inicial automático (RF02)."""
    return demanda_service.create_demanda(db=db, payload=payload, current_user=current_user)


@router.post("/completa", response_model=DemandaCompletaOut, status_code=status.HTTP_201_CREATED)
def create_demanda_completa(
    payload: DemandaCompletaCreate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemandaCompletaOut:
    """Fluxo integrado atômico: cadastra novo empreendedor + demanda + histórico inicial (RF01 + RF02)."""
    return demanda_service.create_empreendedor_e_demanda(
        db=db, payload=payload, current_user=current_user
    )


@router.get("", response_model=DemandaListOut)
def list_demandas(
    status_filter: StatusDemanda | None = Query(default=None, alias="status"),
    categoria: CategoriaDemanda | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    id_empreendedor: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemandaListOut:
    """Lista demandas paginadas com filtro por status, categoria, busca ou empreendedor."""
    return demanda_service.list_demandas(
        db=db,
        status=status_filter.value if status_filter else None,
        categoria=categoria.value if categoria else None,
        q=q,
        id_empreendedor=id_empreendedor,
        limit=limit,
        offset=offset,
    )


@router.get("/{id_demanda}", response_model=DemandaDetailOut)
def get_demanda(
    id_demanda: uuid.UUID,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemandaDetailOut:
    """Retorna detalhes de uma demanda e seu histórico imutável de movimentações."""
    return demanda_service.get_demanda(db=db, id_demanda=id_demanda)


@router.patch("/{id_demanda}/status", response_model=DemandaDetailOut)
def update_demanda_status(
    id_demanda: uuid.UUID,
    payload: DemandaStatusUpdate,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DemandaDetailOut:
    """Atualiza status da demanda registrando evento imutável em HistoricoStatus (RF03)."""
    return demanda_service.update_status(
        db=db,
        id_demanda=id_demanda,
        payload=payload,
        current_user=current_user,
    )
