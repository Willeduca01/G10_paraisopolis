"""Rate limiter em memória para proteção contra força bruta no endpoint de login."""

from dataclasses import dataclass
from threading import Lock
import time

from app.core.config import settings


@dataclass
class _AttemptBucket:
    failures: int
    first_failure_at: float
    blocked_until: float | None = None


class LoginRateLimiter:
    """Controla tentativas consecutivas falhas de login por IP e e-mail."""

    def __init__(self, max_failures: int = 5, window_seconds: int = 900) -> None:
        self._max_failures = max_failures
        self._window_seconds = window_seconds
        self._buckets: dict[str, _AttemptBucket] = {}
        self._lock = Lock()

    def _keys(self, ip: str, email: str) -> tuple[str, str]:
        clean_ip = (ip or "unknown").strip()
        clean_email = (email or "").strip().lower()
        return f"ip_email:{clean_ip}:{clean_email}", f"email:{clean_email}"

    def _prune_if_expired(self, key: str, now: float) -> _AttemptBucket | None:
        bucket = self._buckets.get(key)
        if bucket is None:
            return None
        if bucket.blocked_until is not None and now >= bucket.blocked_until:
            self._buckets.pop(key, None)
            return None
        if bucket.blocked_until is None and (now - bucket.first_failure_at) > self._window_seconds:
            self._buckets.pop(key, None)
            return None
        return bucket

    def check_blocked(self, ip: str, email: str) -> int | None:
        """Retorna segundos restantes de bloqueio ou None se permitido."""
        now = time.monotonic()
        with self._lock:
            for key in self._keys(ip, email):
                bucket = self._prune_if_expired(key, now)
                if bucket and bucket.blocked_until is not None and bucket.blocked_until > now:
                    return max(1, int(bucket.blocked_until - now))
            return None

    def record_failure(self, ip: str, email: str) -> int:
        """Registra falha consecutiva e retorna o maior contador atual."""
        now = time.monotonic()
        max_count = 0
        with self._lock:
            for key in self._keys(ip, email):
                bucket = self._prune_if_expired(key, now)
                if bucket is None:
                    bucket = _AttemptBucket(failures=1, first_failure_at=now)
                    self._buckets[key] = bucket
                else:
                    bucket.failures += 1
                if bucket.failures >= self._max_failures:
                    bucket.blocked_until = now + self._window_seconds
                max_count = max(max_count, bucket.failures)
        return max_count

    def reset_key(self, ip: str, email: str) -> None:
        """Limpa histórico de falhas após autenticação bem-sucedida."""
        with self._lock:
            for key in self._keys(ip, email):
                self._buckets.pop(key, None)

    def clear_all(self) -> None:
        """Remove todos os contadores (utilizado em testes)."""
        with self._lock:
            self._buckets.clear()


login_rate_limiter = LoginRateLimiter(
    max_failures=settings.rate_limit_max_failures,
    window_seconds=settings.rate_limit_window_seconds,
)
