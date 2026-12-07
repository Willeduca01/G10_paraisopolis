"""Serviço de autenticação JWT e proteção contra força bruta."""

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import RateLimitError, UnauthorizedError
from app.core.rate_limit import login_rate_limiter
from app.core.security import create_access_token, verify_password
from app.repositories.usuario_repository import usuario_repository
from app.schemas.auth import TokenResponse
from app.schemas.usuario import UsuarioOut


class AuthService:
    def authenticate(
        self, db: Session, email: str, senha: str, client_ip: str
    ) -> TokenResponse:
        blocked_seconds = login_rate_limiter.check_blocked(client_ip, email)
        if blocked_seconds is not None:
            raise RateLimitError(
                detail="Muitas tentativas de login falhas. Aguarde antes de tentar novamente.",
                retry_after=blocked_seconds,
            )

        usuario = usuario_repository.get_by_email(db, email)
        if usuario is None or not usuario.ativo or not verify_password(senha, usuario.senha_hash):
            failures = login_rate_limiter.record_failure(client_ip, email)
            if failures >= settings.rate_limit_max_failures:
                raise RateLimitError(
                    detail="Muitas tentativas de login falhas. Aguarde antes de tentar novamente.",
                    retry_after=settings.rate_limit_window_seconds,
                )
            raise UnauthorizedError("Credenciais inválidas")

        login_rate_limiter.reset_key(client_ip, email)
        access_token = create_access_token(
            subject=str(usuario.id_usuario),
            perfil=usuario.perfil,
            email=usuario.email,
        )
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
            usuario=UsuarioOut.model_validate(usuario),
        )


auth_service = AuthService()
