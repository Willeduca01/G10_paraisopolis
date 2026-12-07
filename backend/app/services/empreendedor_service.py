"""Serviço de empreendedores: unicidade RF01, busca e perfil consolidado RF04."""

import uuid
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import ensure_utc, utc_now
from app.models.empreendedor import Empreendedor
from app.repositories.empreendedor_repository import empreendedor_repository
from app.schemas.empreendedor import (
    DemandaResumoPerfilOut,
    EmpreendedorCreate,
    EmpreendedorListOut,
    EmpreendedorOut,
    EmpreendedorPerfilOut,
    EmpreendedorResumoOut,
    EmpreendedorUpdate,
)
from app.schemas.historico_status import HistoricoStatusOut


class EmpreendedorService:
    def _raise_duplicate_conflict(self, campo: str, existing: Empreendedor) -> None:
        mensagem = (
            "Telefone/WhatsApp já cadastrado no sistema."
            if campo == "telefone_whatsapp"
            else "CPF/CNPJ já cadastrado no sistema."
        )
        resumo = EmpreendedorResumoOut.model_validate(existing).model_dump(mode="json")
        raise ConflictError(
            detail=mensagem,
            code="EMPREENDEDOR_DUPLICADO",
            extra={
                "campo_duplicado": campo,
                "empreendedor_existente": resumo,
            },
        )

    def validate_uniqueness(
        self,
        db: Session,
        telefone_whatsapp: str,
        documento_cpf_cnpj: str | None,
        exclude_id: uuid.UUID | None = None,
    ) -> None:
        by_phone = empreendedor_repository.get_by_telefone(db, telefone_whatsapp)
        if by_phone is not None and by_phone.id_empreendedor != exclude_id:
            self._raise_duplicate_conflict("telefone_whatsapp", by_phone)

        if documento_cpf_cnpj:
            by_doc = empreendedor_repository.get_by_documento(db, documento_cpf_cnpj)
            if by_doc is not None and by_doc.id_empreendedor != exclude_id:
                self._raise_duplicate_conflict("documento_cpf_cnpj", by_doc)

    def create_empreendedor(
        self, db: Session, payload: EmpreendedorCreate, commit: bool = True
    ) -> Empreendedor:
        self.validate_uniqueness(
            db,
            telefone_whatsapp=payload.telefone_whatsapp,
            documento_cpf_cnpj=payload.documento_cpf_cnpj,
        )
        empreendedor = Empreendedor(
            nome_completo=payload.nome_completo,
            telefone_whatsapp=payload.telefone_whatsapp,
            documento_cpf_cnpj=payload.documento_cpf_cnpj,
            nome_negocio=payload.nome_negocio,
            setor_atividade=payload.setor_atividade,
            bairro_territorio=payload.bairro_territorio,
        )
        empreendedor_repository.create(db, empreendedor)
        if commit:
            db.commit()
            db.refresh(empreendedor)
        return empreendedor

    def search(
        self, db: Session, q: str | None, limit: int, offset: int
    ) -> EmpreendedorListOut:
        rows, total = empreendedor_repository.search_paginated(db, q=q, limit=limit, offset=offset)
        return EmpreendedorListOut(
            items=[EmpreendedorOut.model_validate(item) for item in rows],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get_perfil_consolidado(
        self, db: Session, id_empreendedor: uuid.UUID
    ) -> EmpreendedorPerfilOut:
        emp = empreendedor_repository.get_by_id_with_demandas_and_history(db, id_empreendedor)
        if emp is None:
            raise NotFoundError("Empreendedor não encontrado.")

        demandas_out: list[DemandaResumoPerfilOut] = []
        timeline: list[HistoricoStatusOut] = []

        demandas_sorted = sorted(
            emp.demandas,
            key=lambda d: ensure_utc(d.aberto_em),
            reverse=True,
        )

        for demanda in demandas_sorted:
            hist_sorted = sorted(
                demanda.historico,
                key=lambda h: ensure_utc(h.registrado_em),
                reverse=True,
            )
            hist_items: list[HistoricoStatusOut] = []
            for h in hist_sorted:
                item = HistoricoStatusOut(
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
                hist_items.append(item)
                timeline.append(item)

            demandas_out.append(
                DemandaResumoPerfilOut(
                    id_demanda=demanda.id_demanda,
                    id_empreendedor=demanda.id_empreendedor,
                    id_responsavel=demanda.id_responsavel,
                    responsavel_nome=demanda.responsavel.nome if demanda.responsavel else None,
                    categoria=demanda.categoria,
                    descricao=demanda.descricao,
                    status_atual=demanda.status_atual,
                    canal_origem=demanda.canal_origem,
                    aberto_em=ensure_utc(demanda.aberto_em),
                    concluido_em=ensure_utc(demanda.concluido_em),
                    historico=hist_items,
                )
            )

        timeline.sort(key=lambda item: ensure_utc(item.registrado_em), reverse=True)

        return EmpreendedorPerfilOut(
            empreendedor=EmpreendedorOut.model_validate(emp),
            demandas=demandas_out,
            linha_do_tempo=timeline,
        )

    def update_empreendedor(
        self, db: Session, id_empreendedor: uuid.UUID, payload: EmpreendedorUpdate
    ) -> EmpreendedorOut:
        emp = empreendedor_repository.get_by_id(db, id_empreendedor)
        if emp is None:
            raise NotFoundError("Empreendedor não encontrado.")

        new_phone = payload.telefone_whatsapp or emp.telefone_whatsapp
        new_doc = (
            payload.documento_cpf_cnpj
            if "documento_cpf_cnpj" in payload.model_fields_set
            else emp.documento_cpf_cnpj
        )
        self.validate_uniqueness(
            db,
            telefone_whatsapp=new_phone,
            documento_cpf_cnpj=new_doc,
            exclude_id=emp.id_empreendedor,
        )

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(emp, field, value)
        emp.atualizado_em = utc_now()

        db.commit()
        db.refresh(emp)
        return EmpreendedorOut.model_validate(emp)

    def delete_empreendedor(self, db: Session, id_empreendedor: uuid.UUID) -> None:
        emp = empreendedor_repository.get_by_id(db, id_empreendedor)
        if emp is None:
            raise NotFoundError("Empreendedor não encontrado.")
        if empreendedor_repository.count_demandas(db, id_empreendedor) > 0:
            raise ConflictError(
                detail="Não é permitido excluir empreendedor vinculado a demandas.",
                code="EMPREENDEDOR_COM_DEMANDAS",
            )
        empreendedor_repository.delete(db, emp)
        db.commit()


empreendedor_service = EmpreendedorService()
