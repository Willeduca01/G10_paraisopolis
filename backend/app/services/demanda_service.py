"""Serviço de demandas e transições de status com histórico imutável (RF02 e RF03)."""

from datetime import timedelta
import uuid
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.core.security import ensure_utc, utc_now
from app.models.demanda import Demanda
from app.models.enums import StatusDemanda
from app.models.historico_status import HistoricoStatus
from app.models.usuario import Usuario
from app.repositories.demanda_repository import demanda_repository
from app.repositories.empreendedor_repository import empreendedor_repository
from app.repositories.historico_repository import historico_repository
from app.schemas.demanda import (
    DemandaCompletaCreate,
    DemandaCompletaOut,
    DemandaCreate,
    DemandaDetailOut,
    DemandaListOut,
    DemandaOut,
    DemandaStatusUpdate,
)
from app.schemas.empreendedor import EmpreendedorOut, EmpreendedorResumoOut
from app.schemas.historico_status import HistoricoStatusOut
from app.services.empreendedor_service import empreendedor_service


class DemandaService:
    def _to_demanda_out(self, demanda: Demanda) -> DemandaOut:
        return DemandaOut(
            id_demanda=demanda.id_demanda,
            id_empreendedor=demanda.id_empreendedor,
            id_responsavel=demanda.id_responsavel,
            categoria=demanda.categoria,
            descricao=demanda.descricao,
            status_atual=demanda.status_atual,
            canal_origem=demanda.canal_origem,
            aberto_em=ensure_utc(demanda.aberto_em),
            concluido_em=ensure_utc(demanda.concluido_em),
            empreendedor_nome=demanda.empreendedor.nome_completo if demanda.empreendedor else None,
            empreendedor_telefone=(
                demanda.empreendedor.telefone_whatsapp if demanda.empreendedor else None
            ),
            responsavel_nome=demanda.responsavel.nome if demanda.responsavel else None,
        )

    def _to_demanda_detail_out(self, demanda: Demanda) -> DemandaDetailOut:
        base = self._to_demanda_out(demanda).model_dump()
        hist_sorted = sorted(
            demanda.historico,
            key=lambda h: ensure_utc(h.registrado_em),
            reverse=True,
        )
        historico = [
            HistoricoStatusOut(
                id_historico=h.id_historico,
                id_demanda=h.id_demanda,
                id_usuario=h.id_usuario,
                usuario_nome=h.usuario.nome if h.usuario else None,
                status_anterior=h.status_anterior,
                status_novo=h.status_novo,
                observacao=h.observacao,
                registrado_em=ensure_utc(h.registrado_em),
                categoria_demanda=demanda.categoria,
            )
            for h in hist_sorted
        ]
        emp_resumo = (
            EmpreendedorResumoOut.model_validate(demanda.empreendedor)
            if demanda.empreendedor
            else None
        )
        return DemandaDetailOut(**base, empreendedor=emp_resumo, historico=historico)

    def _create_demanda_internal(
        self,
        db: Session,
        id_empreendedor: uuid.UUID,
        categoria: str,
        descricao: str,
        canal_origem: str,
        status_inicial: StatusDemanda,
        observacao: str | None,
        current_user: Usuario,
    ) -> Demanda:
        now = utc_now()
        demanda = Demanda(
            id_empreendedor=id_empreendedor,
            id_responsavel=current_user.id_usuario,
            categoria=categoria,
            descricao=descricao,
            status_atual=StatusDemanda.RECEBIDO.value,
            canal_origem=canal_origem,
            aberto_em=now,
            concluido_em=None,
        )
        demanda_repository.create(db, demanda)

        obs_abertura = observacao if status_inicial == StatusDemanda.RECEBIDO else "Abertura da demanda"
        historico_inicial = HistoricoStatus(
            id_demanda=demanda.id_demanda,
            id_usuario=current_user.id_usuario,
            status_anterior=None,
            status_novo=StatusDemanda.RECEBIDO.value,
            observacao=obs_abertura,
            registrado_em=now,
        )
        historico_repository.create(db, historico_inicial)

        if status_inicial != StatusDemanda.RECEBIDO:
            transition_time = now + timedelta(milliseconds=1)
            demanda.status_atual = status_inicial.value
            if status_inicial == StatusDemanda.CONCLUIDO:
                demanda.concluido_em = transition_time
            historico_transicao = HistoricoStatus(
                id_demanda=demanda.id_demanda,
                id_usuario=current_user.id_usuario,
                status_anterior=StatusDemanda.RECEBIDO.value,
                status_novo=status_inicial.value,
                observacao=observacao,
                registrado_em=transition_time,
            )
            historico_repository.create(db, historico_transicao)

        return demanda

    def create_demanda(
        self, db: Session, payload: DemandaCreate, current_user: Usuario
    ) -> DemandaDetailOut:
        emp = empreendedor_repository.get_by_id(db, payload.id_empreendedor)
        if emp is None:
            raise NotFoundError("Empreendedor não encontrado.")

        demanda = self._create_demanda_internal(
            db=db,
            id_empreendedor=emp.id_empreendedor,
            categoria=payload.categoria.value,
            descricao=payload.descricao,
            canal_origem=payload.canal_origem.value,
            status_inicial=payload.status_inicial,
            observacao=payload.observacao,
            current_user=current_user,
        )
        db.commit()
        detailed = demanda_repository.get_by_id_with_details(db, demanda.id_demanda)
        return self._to_demanda_detail_out(detailed)

    def create_empreendedor_e_demanda(
        self, db: Session, payload: DemandaCompletaCreate, current_user: Usuario
    ) -> DemandaCompletaOut:
        empreendedor = empreendedor_service.create_empreendedor(
            db, payload.empreendedor, commit=False
        )
        demanda = self._create_demanda_internal(
            db=db,
            id_empreendedor=empreendedor.id_empreendedor,
            categoria=payload.demanda.categoria.value,
            descricao=payload.demanda.descricao,
            canal_origem=payload.demanda.canal_origem.value,
            status_inicial=payload.demanda.status_inicial,
            observacao=payload.demanda.observacao,
            current_user=current_user,
        )
        db.commit()
        db.refresh(empreendedor)
        detailed = demanda_repository.get_by_id_with_details(db, demanda.id_demanda)
        return DemandaCompletaOut(
            empreendedor=EmpreendedorOut.model_validate(empreendedor),
            demanda=self._to_demanda_detail_out(detailed),
        )

    def list_demandas(
        self,
        db: Session,
        status: str | None = None,
        categoria: str | None = None,
        q: str | None = None,
        id_empreendedor: uuid.UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> DemandaListOut:
        rows, total = demanda_repository.list_paginated(
            db=db,
            status=status,
            categoria=categoria,
            q=q,
            id_empreendedor=id_empreendedor,
            limit=limit,
            offset=offset,
        )
        return DemandaListOut(
            items=[self._to_demanda_out(row) for row in rows],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get_demanda(self, db: Session, id_demanda: uuid.UUID) -> DemandaDetailOut:
        demanda = demanda_repository.get_by_id_with_details(db, id_demanda)
        if demanda is None:
            raise NotFoundError("Demanda não encontrada.")
        return self._to_demanda_detail_out(demanda)

    def update_status(
        self,
        db: Session,
        id_demanda: uuid.UUID,
        payload: DemandaStatusUpdate,
        current_user: Usuario,
    ) -> DemandaDetailOut:
        demanda = demanda_repository.get_by_id_with_details(db, id_demanda)
        if demanda is None:
            raise NotFoundError("Demanda não encontrada.")

        status_anterior = demanda.status_atual
        status_novo = payload.status_novo.value

        if status_anterior == status_novo:
            raise BadRequestError("A demanda já se encontra no status informado.")

        now = utc_now()
        demanda.status_atual = status_novo
        if status_novo == StatusDemanda.CONCLUIDO.value:
            demanda.concluido_em = now
        elif status_anterior == StatusDemanda.CONCLUIDO.value:
            demanda.concluido_em = None

        historico = HistoricoStatus(
            id_demanda=demanda.id_demanda,
            id_usuario=current_user.id_usuario,
            status_anterior=status_anterior,
            status_novo=status_novo,
            observacao=payload.observacao,
            registrado_em=now,
        )
        historico_repository.create(db, historico)
        db.commit()

        updated = demanda_repository.get_by_id_with_details(db, id_demanda)
        return self._to_demanda_detail_out(updated)


demanda_service = DemandaService()
