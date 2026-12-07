"""Schemas de Histórico de Status (append-only)."""

from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict

from app.models.enums import StatusDemanda


class HistoricoStatusOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_historico: uuid.UUID
    id_demanda: uuid.UUID
    id_usuario: uuid.UUID
    usuario_nome: str | None = None
    status_anterior: str | None = None
    status_novo: StatusDemanda
    observacao: str | None = None
    registrado_em: datetime
    categoria_demanda: str | None = None
