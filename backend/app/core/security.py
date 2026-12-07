"""Utilitários de segurança: Bcrypt (12 rodadas), PyJWT e normalização UTC."""

from datetime import datetime, timedelta, timezone
from typing import Any
import jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.exceptions import UnauthorizedError

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,
)


def utc_now() -> datetime:
    """Retorna datetime atual com fuso UTC."""
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime | None) -> datetime | None:
    """Garante timezone UTC em timestamps retornados pelo SQLite ou PostgreSQL."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def hash_password(plain_password: str) -> str:
    """Gera hash Bcrypt com 12 rodadas."""
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verifica senha em texto contra hash Bcrypt armazenado."""
    if not plain_password or not password_hash:
        return False
    return pwd_context.verify(plain_password, password_hash)


def create_access_token(
    subject: str,
    perfil: str,
    email: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Emite token JWT assinado via PyJWT com expiração padrão de 60 minutos."""
    now = utc_now()
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload: dict[str, Any] = {
        "sub": subject,
        "perfil": perfil,
        "email": email,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    """Valida e decodifica token JWT, lançando UnauthorizedError em qualquer falha."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        if not payload.get("sub"):
            raise UnauthorizedError("Token inválido.")
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Sessão expirada. Faça login novamente.") from exc
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("Token de autenticação inválido.") from exc
