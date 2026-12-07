"""Repositório de demandas e agregações operacionais."""

from datetime import datetime
import re
import uuid
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.demanda import Demanda
from app.models.empreendedor import Empreendedor
from app.models.historico_status import HistoricoStatus


class DemandaRepository:
    def get_by_id(self, db: Session, id_demanda: uuid.UUID) -> Demanda | None:
        return db.scalar(select(Demanda).where(Demanda.id_demanda == id_demanda))

    def get_by_id_with_details(self, db: Session, id_demanda: uuid.UUID) -> Demanda | None:
        stmt = (
            select(Demanda)
            .where(Demanda.id_demanda == id_demanda)
            .options(
                joinedload(Demanda.empreendedor),
                joinedload(Demanda.responsavel),
                selectinload(Demanda.historico).selectinload(HistoricoStatus.usuario),
            )
        )
        return db.scalar(stmt)

    def list_paginated(
        self,
        db: Session,
        status: str | None = None,
        categoria: str | None = None,
        q: str | None = None,
        id_empreendedor: uuid.UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Demanda], int]:
        stmt = (
            select(Demanda)
            .join(Demanda.empreendedor)
            .options(
                joinedload(Demanda.empreendedor),
                joinedload(Demanda.responsavel),
            )
        )
        count_stmt = select(func.count(Demanda.id_demanda)).join(Demanda.empreendedor)

        conditions = []
        if status:
            conditions.append(Demanda.status_atual == status)
        if categoria:
            conditions.append(Demanda.categoria == categoria)
        if id_empreendedor:
            conditions.append(Demanda.id_empreendedor == id_empreendedor)
        if q and q.strip():
            term = q.strip()
            digits = re.sub(r"\D", "", term)
            is_phone_query = bool(digits) and (
                bool(re.fullmatch(r"[\d\s()+-]+", term)) or len(digits) >= 8
            )
            search_filters = [
                Empreendedor.nome_completo.ilike(f"%{term}%"),
                Demanda.descricao.ilike(f"%{term}%"),
            ]
            if is_phone_query:
                search_filters.append(Empreendedor.telefone_whatsapp.contains(digits))
            conditions.append(or_(*search_filters))

        for cond in conditions:
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        total = db.scalar(count_stmt) or 0
        rows = list(
            db.scalars(
                stmt.order_by(Demanda.aberto_em.desc()).limit(limit).offset(offset)
            )
        )
        return rows, int(total)

    def create(self, db: Session, demanda: Demanda) -> Demanda:
        db.add(demanda)
        db.flush()
        return demanda

    def list_for_indicadores(
        self,
        db: Session,
        start_dt: datetime | None = None,
        end_dt: datetime | None = None,
    ) -> list[Demanda]:
        stmt = select(Demanda).options(selectinload(Demanda.historico))
        if start_dt is not None:
            stmt = stmt.where(Demanda.aberto_em >= start_dt)
        if end_dt is not None:
            stmt = stmt.where(Demanda.aberto_em < end_dt)
        return list(db.scalars(stmt))


demanda_repository = DemandaRepository()
