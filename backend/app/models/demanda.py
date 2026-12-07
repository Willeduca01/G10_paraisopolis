"""Entidade ORM Demanda (demandas)."""

from datetime import datetime
from typing import Optional
import uuid
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.security import utc_now
from app.db.base import Base


class Demanda(Base):
    """Solicitação de apoio registrada para um microempreendedor."""

    __tablename__ = "demandas"
    __table_args__ = (
        CheckConstraint(
            "categoria IN ('capacitacao', 'microcredito', 'mentoria', 'regularizacao')",
            name="ck_demandas_categoria",
        ),
        CheckConstraint(
            "status_atual IN ('recebido', 'em_analise', 'encaminhado', 'concluido')",
            name="ck_demandas_status_atual",
        ),
        CheckConstraint(
            "canal_origem IN ('presencial', 'whatsapp', 'indicacao')",
            name="ck_demandas_canal_origem",
        ),
    )

    id_demanda: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    id_empreendedor: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("empreendedores.id_empreendedor", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    id_responsavel: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("usuarios.id_usuario", ondelete="RESTRICT"),
        nullable=False,
    )
    categoria: Mapped[str] = mapped_column(String(30), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=False)
    status_atual: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="recebido",
        index=True,
    )
    canal_origem: Mapped[str] = mapped_column(String(20), nullable=False)
    aberto_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )
    concluido_em: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    empreendedor = relationship("Empreendedor", back_populates="demandas")
    responsavel = relationship("Usuario", back_populates="demandas_responsaveis")
    historico = relationship(
        "HistoricoStatus",
        back_populates="demanda",
        order_by="desc(HistoricoStatus.registrado_em)",
        passive_deletes="all",
    )
