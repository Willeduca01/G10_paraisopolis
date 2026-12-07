"""Entidade ORM HistoricoStatus (historico_status) estritamente imutável (append-only)."""

from datetime import datetime
from typing import Optional
import uuid
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, Uuid, event
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.security import utc_now
from app.db.base import Base


class HistoricoStatus(Base):
    """Linha do tempo auditável e imutável de transições de status das demandas."""

    __tablename__ = "historico_status"
    __table_args__ = (
        CheckConstraint(
            "status_anterior IS NULL OR status_anterior IN ('recebido', 'em_analise', 'encaminhado', 'concluido')",
            name="ck_historico_status_anterior",
        ),
        CheckConstraint(
            "status_novo IN ('recebido', 'em_analise', 'encaminhado', 'concluido')",
            name="ck_historico_status_novo",
        ),
    )

    id_historico: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    id_demanda: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("demandas.id_demanda", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    id_usuario: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("usuarios.id_usuario", ondelete="RESTRICT"),
        nullable=False,
    )
    status_anterior: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    status_novo: Mapped[str] = mapped_column(String(20), nullable=False)
    observacao: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    registrado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )

    demanda = relationship("Demanda", back_populates="historico")
    usuario = relationship("Usuario", back_populates="historicos_registrados")


@event.listens_for(HistoricoStatus, "before_update")
def _prevent_historico_update(_mapper, _connection, _target) -> None:
    raise ValueError("HistoricoStatus é estritamente imutável (append-only).")


@event.listens_for(HistoricoStatus, "before_delete")
def _prevent_historico_delete(_mapper, _connection, _target) -> None:
    raise ValueError("HistoricoStatus é estritamente imutável (append-only).")
