"""Schemas de Empreendedor."""

from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.historico_status import HistoricoStatusOut
from app.schemas.validators import (
    normalize_cpf_cnpj,
    normalize_phone,
    reject_html_or_script,
    reject_html_or_script_required,
)


class EmpreendedorBase(BaseModel):
    nome_completo: str = Field(min_length=2, max_length=180)
    telefone_whatsapp: str = Field(min_length=10, max_length=25)
    documento_cpf_cnpj: str | None = Field(default=None, max_length=25)
    nome_negocio: str | None = Field(default=None, max_length=180)
    setor_atividade: str = Field(min_length=2, max_length=120)
    bairro_territorio: str = Field(default="Paraisópolis", min_length=2, max_length=120)

    @field_validator("nome_completo", "setor_atividade", "bairro_territorio")
    @classmethod
    def validate_required_text(cls, v: str) -> str:
        return reject_html_or_script_required(v)

    @field_validator("nome_negocio")
    @classmethod
    def validate_optional_text(cls, v: str | None) -> str | None:
        return reject_html_or_script(v)

    @field_validator("telefone_whatsapp")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        return normalize_phone(v)

    @field_validator("documento_cpf_cnpj")
    @classmethod
    def validate_doc(cls, v: str | None) -> str | None:
        return normalize_cpf_cnpj(v)


class EmpreendedorCreate(EmpreendedorBase):
    pass


class EmpreendedorUpdate(BaseModel):
    nome_completo: str | None = Field(default=None, min_length=2, max_length=180)
    telefone_whatsapp: str | None = Field(default=None, min_length=10, max_length=25)
    documento_cpf_cnpj: str | None = Field(default=None, max_length=25)
    nome_negocio: str | None = Field(default=None, max_length=180)
    setor_atividade: str | None = Field(default=None, min_length=2, max_length=120)
    bairro_territorio: str | None = Field(default=None, min_length=2, max_length=120)

    @field_validator("nome_completo", "setor_atividade", "bairro_territorio")
    @classmethod
    def validate_text_if_present(cls, v: str | None) -> str | None:
        if v is None:
            return None
        return reject_html_or_script_required(v)

    @field_validator("nome_negocio")
    @classmethod
    def validate_optional_text(cls, v: str | None) -> str | None:
        return reject_html_or_script(v)

    @field_validator("telefone_whatsapp")
    @classmethod
    def validate_phone_if_present(cls, v: str | None) -> str | None:
        if v is None:
            return None
        return normalize_phone(v)

    @field_validator("documento_cpf_cnpj")
    @classmethod
    def validate_doc_if_present(cls, v: str | None) -> str | None:
        return normalize_cpf_cnpj(v)


class EmpreendedorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_empreendedor: uuid.UUID
    nome_completo: str
    telefone_whatsapp: str
    documento_cpf_cnpj: str | None = None
    nome_negocio: str | None = None
    setor_atividade: str
    bairro_territorio: str
    criado_em: datetime
    atualizado_em: datetime


class EmpreendedorResumoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_empreendedor: uuid.UUID
    nome_completo: str
    telefone_whatsapp: str
    nome_negocio: str | None = None
    setor_atividade: str
    bairro_territorio: str


class EmpreendedorListOut(BaseModel):
    items: list[EmpreendedorOut]
    total: int
    limit: int
    offset: int


class DemandaResumoPerfilOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_demanda: uuid.UUID
    id_empreendedor: uuid.UUID
    id_responsavel: uuid.UUID
    responsavel_nome: str | None = None
    categoria: str
    descricao: str
    status_atual: str
    canal_origem: str
    aberto_em: datetime
    concluido_em: datetime | None = None
    historico: list[HistoricoStatusOut] = []


class EmpreendedorPerfilOut(BaseModel):
    empreendedor: EmpreendedorOut
    demandas: list[DemandaResumoPerfilOut]
    linha_do_tempo: list[HistoricoStatusOut]
