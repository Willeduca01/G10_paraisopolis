"""Repositório append-only de Histórico de Status (sem métodos UPDATE ou DELETE)."""

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.historico_status import HistoricoStatus


class HistoricoRepository:
    """Permite apenas inserção e leitura do histórico imutável de demandas."""

    def create(self, db: Session, historico: HistoricoStatus) -> HistoricoStatus:
        db.add(historico)
        db.flush()
        return historico

    def list_by_demanda(self, db: Session, id_demanda: uuid.UUID) -> list[HistoricoStatus]:
        stmt = (
            select(HistoricoStatus)
            .where(HistoricoStatus.id_demanda == id_demanda)
            .options(joinedload(HistoricoStatus.usuario))
            .order_by(HistoricoStatus.registrado_em.desc())
        )
        return list(db.scalars(stmt))


historico_repository = HistoricoRepository()
