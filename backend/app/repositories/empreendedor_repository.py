"""Repositório de empreendedores com busca parametrizada por nome ou WhatsApp."""

import re
import uuid
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.demanda import Demanda
from app.models.empreendedor import Empreendedor
from app.models.historico_status import HistoricoStatus


class EmpreendedorRepository:
    def get_by_id(self, db: Session, id_empreendedor: uuid.UUID) -> Empreendedor | None:
        return db.scalar(
            select(Empreendedor).where(Empreendedor.id_empreendedor == id_empreendedor)
        )

    def get_by_id_with_demandas_and_history(
        self, db: Session, id_empreendedor: uuid.UUID
    ) -> Empreendedor | None:
        stmt = (
            select(Empreendedor)
            .where(Empreendedor.id_empreendedor == id_empreendedor)
            .options(
                selectinload(Empreendedor.demandas).selectinload(Demanda.responsavel),
                selectinload(Empreendedor.demandas)
                .selectinload(Demanda.historico)
                .selectinload(HistoricoStatus.usuario),
            )
        )
        return db.scalar(stmt)

    def get_by_telefone(self, db: Session, telefone_normalizado: str) -> Empreendedor | None:
        return db.scalar(
            select(Empreendedor).where(Empreendedor.telefone_whatsapp == telefone_normalizado)
        )

    def get_by_documento(self, db: Session, documento_normalizado: str) -> Empreendedor | None:
        return db.scalar(
            select(Empreendedor).where(Empreendedor.documento_cpf_cnpj == documento_normalizado)
        )

    def search_paginated(
        self, db: Session, q: str | None, limit: int, offset: int
    ) -> tuple[list[Empreendedor], int]:
        stmt = select(Empreendedor)
        count_stmt = select(func.count(Empreendedor.id_empreendedor))

        if q and q.strip():
            term = q.strip()
            digits = re.sub(r"\D", "", term)
            is_phone_query = bool(digits) and (
                bool(re.fullmatch(r"[\d\s()+-]+", term)) or len(digits) >= 8
            )
            filters = [
                Empreendedor.nome_completo.ilike(f"%{term}%"),
                Empreendedor.nome_negocio.ilike(f"%{term}%"),
            ]
            if is_phone_query:
                filters.append(Empreendedor.telefone_whatsapp.contains(digits))
            condition = or_(*filters)
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        total = db.scalar(count_stmt) or 0
        rows = list(
            db.scalars(
                stmt.order_by(Empreendedor.atualizado_em.desc(), Empreendedor.criado_em.desc())
                .limit(limit)
                .offset(offset)
            )
        )
        return rows, int(total)

    def create(self, db: Session, empreendedor: Empreendedor) -> Empreendedor:
        db.add(empreendedor)
        db.flush()
        return empreendedor

    def count_demandas(self, db: Session, id_empreendedor: uuid.UUID) -> int:
        count = db.scalar(
            select(func.count(Demanda.id_demanda)).where(
                Demanda.id_empreendedor == id_empreendedor
            )
        )
        return int(count or 0)

    def delete(self, db: Session, empreendedor: Empreendedor) -> None:
        db.delete(empreendedor)
        db.flush()


empreendedor_repository = EmpreendedorRepository()
