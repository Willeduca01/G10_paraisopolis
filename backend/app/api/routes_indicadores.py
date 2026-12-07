"""Rotas de indicadores operacionais (RF05)."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.usuario import Usuario
from app.schemas.indicadores import IndicadoresOut
from app.services.indicadores_service import indicadores_service

router = APIRouter(prefix="/indicadores", tags=["Indicadores"])


@router.get("", response_model=IndicadoresOut)
def get_indicadores(
    mes: str | None = Query(default=None, description="Filtro opcional YYYY-MM"),
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IndicadoresOut:
    """Retorna contagem por status, categoria, taxa de conclusão e tempo médio de triagem."""
    return indicadores_service.get_indicadores(db=db, mes=mes)
