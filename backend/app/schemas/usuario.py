"""Schemas de Usuário."""

from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import PerfilUsuario
from app.schemas.validators import reject_html_or_script_required


class UsuarioCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=150)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)
    perfil: PerfilUsuario

    @field_validator("nome")
    @classmethod
    def validate_nome(cls, v: str) -> str:
        return reject_html_or_script_required(v)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()


class UsuarioAtivoUpdate(BaseModel):
    ativo: bool


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_usuario: uuid.UUID
    nome: str
    email: str
    perfil: PerfilUsuario
    ativo: bool
    criado_em: datetime


class UsuarioListOut(BaseModel):
    items: list[UsuarioOut]
    total: int
    limit: int
    offset: int
