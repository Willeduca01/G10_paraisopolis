"""Entidade ORM Empreendedor (empreendedores)."""

from datetime import datetime
from typing import Optional
import uuid
from sqlalchemy import DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.security import utc_now
from app.db.base import Base


class Empreendedor(Base):
    """Microempreendedor local atendido pelo G10 Favelas."""

    __tablename__ = "empreendedores"

    id_empreendedor: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    nome_completo: Mapped[str] = mapped_column(String(180), nullable=False)
    telefone_whatsapp: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True,
        index=True,
    )
    documento_cpf_cnpj: Mapped[Optional[str]] = mapped_column(
        String(14),
        nullable=True,
        unique=True,
    )
    nome_negocio: Mapped[Optional[str]] = mapped_column(String(180), nullable=True)
    setor_atividade: Mapped[str] = mapped_column(String(120), nullable=False)
    bairro_territorio: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        default="Paraisópolis",
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now,
    )

    demandas = relationship(
        "Demanda",
        back_populates="empreendedor",
        passive_deletes="all",
        order_by="desc(Demanda.aberto_em)",
    )
