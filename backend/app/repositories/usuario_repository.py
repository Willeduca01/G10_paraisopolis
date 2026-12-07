"""Repositório de usuários."""

import uuid
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.usuario import Usuario


class UsuarioRepository:
    def get_by_id(self, db: Session, id_usuario: uuid.UUID) -> Usuario | None:
        return db.scalar(select(Usuario).where(Usuario.id_usuario == id_usuario))

    def get_by_email(self, db: Session, email: str) -> Usuario | None:
        normalized = email.strip().lower()
        return db.scalar(select(Usuario).where(func.lower(Usuario.email) == normalized))

    def list_paginated(self, db: Session, limit: int, offset: int) -> tuple[list[Usuario], int]:
        total = db.scalar(select(func.count(Usuario.id_usuario))) or 0
        rows = list(
            db.scalars(
                select(Usuario)
                .order_by(Usuario.criado_em.desc())
                .limit(limit)
                .offset(offset)
            )
        )
        return rows, int(total)

    def create(self, db: Session, usuario: Usuario) -> Usuario:
        db.add(usuario)
        db.flush()
        return usuario

    def set_ativo(self, db: Session, usuario: Usuario, ativo: bool) -> Usuario:
        usuario.ativo = ativo
        db.flush()
        return usuario


usuario_repository = UsuarioRepository()
