"""Serviço de gestão de usuários (restrito a coordenadores)."""

import uuid
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.usuario import Usuario
from app.repositories.usuario_repository import usuario_repository
from app.schemas.usuario import UsuarioCreate, UsuarioListOut, UsuarioOut


class UsuarioService:
    def list_usuarios(self, db: Session, limit: int, offset: int) -> UsuarioListOut:
        rows, total = usuario_repository.list_paginated(db, limit=limit, offset=offset)
        return UsuarioListOut(
            items=[UsuarioOut.model_validate(u) for u in rows],
            total=total,
            limit=limit,
            offset=offset,
        )

    def create_usuario(self, db: Session, payload: UsuarioCreate) -> UsuarioOut:
        existing = usuario_repository.get_by_email(db, payload.email)
        if existing is not None:
            raise ConflictError(
                detail="Já existe um usuário cadastrado com este e-mail.",
                code="EMAIL_DUPLICADO",
            )
        usuario = Usuario(
            nome=payload.nome,
            email=payload.email,
            senha_hash=hash_password(payload.senha),
            perfil=payload.perfil.value,
            ativo=True,
        )
        usuario_repository.create(db, usuario)
        db.commit()
        db.refresh(usuario)
        return UsuarioOut.model_validate(usuario)

    def set_ativo(
        self,
        db: Session,
        id_usuario: uuid.UUID,
        ativo: bool,
        current_user: Usuario,
    ) -> UsuarioOut:
        usuario = usuario_repository.get_by_id(db, id_usuario)
        if usuario is None:
            raise NotFoundError("Usuário não encontrado.")
        if usuario.id_usuario == current_user.id_usuario and not ativo:
            raise BadRequestError("Não é permitido desativar a própria conta autenticada.")
        usuario_repository.set_ativo(db, usuario, ativo)
        db.commit()
        db.refresh(usuario)
        return UsuarioOut.model_validate(usuario)


usuario_service = UsuarioService()
