"""Schemas de Demanda e operação integrada Empreendedor + Demanda."""

from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import CanalOrigem, CategoriaDemanda, StatusDemanda
from app.schemas.empreendedor import EmpreendedorCreate, EmpreendedorOut, EmpreendedorResumoOut
from app.schemas.historico_status import HistoricoStatusOut
from app.schemas.validators import reject_html_or_script, reject_html_or_script_required


class DemandaCreate(BaseModel):
    id_empreendedor: uuid.UUID
    categoria: CategoriaDemanda
    descricao: str = Field(min_length=3, max_length=2000)
    canal_origem: CanalOrigem
    status_inicial: StatusDemanda = StatusDemanda.RECEBIDO
    observacao: str | None = Field(default=None, max_length=1000)

    @field_validator("descricao")
    @classmethod
    def validate_descricao(cls, v: str) -> str:
        return reject_html_or_script_required(v)

    @field_validator("observacao")
    @classmethod
    def validate_observacao(cls, v: str | None) -> str | None:
        return reject_html_or_script(v)


class DemandaDadosInline(BaseModel):
    categoria: CategoriaDemanda
    descricao: str = Field(min_length=3, max_length=2000)
    canal_origem: CanalOrigem
    status_inicial: StatusDemanda = StatusDemanda.RECEBIDO
    observacao: str | None = Field(default=None, max_length=1000)

    @field_validator("descricao")
    @classmethod
    def validate_descricao(cls, v: str) -> str:
        return reject_html_or_script_required(v)

    @field_validator("observacao")
    @classmethod
    def validate_observacao(cls, v: str | None) -> str | None:
        return reject_html_or_script(v)


class DemandaCompletaCreate(BaseModel):
    empreendedor: EmpreendedorCreate
    demanda: DemandaDadosInline


class DemandaStatusUpdate(BaseModel):
    status_novo: StatusDemanda
    observacao: str | None = Field(default=None, max_length=1000)

    @field_validator("observacao")
    @classmethod
    def validate_observacao(cls, v: str | None) -> str | None:
        return reject_html_or_script(v)


class DemandaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_demanda: uuid.UUID
    id_empreendedor: uuid.UUID
    id_responsavel: uuid.UUID
    categoria: CategoriaDemanda
    descricao: str
    status_atual: StatusDemanda
    canal_origem: CanalOrigem
    aberto_em: datetime
    concluido_em: datetime | None = None
    empreendedor_nome: str | None = None
    empreendedor_telefone: str | None = None
    responsavel_nome: str | None = None


class DemandaDetailOut(DemandaOut):
    empreendedor: EmpreendedorResumoOut | None = None
    historico: list[HistoricoStatusOut] = []


class DemandaCompletaOut(BaseModel):
    empreendedor: EmpreendedorOut
    demanda: DemandaDetailOut


class DemandaListOut(BaseModel):
    items: list[DemandaOut]
    total: int
    limit: int
    offset: int
