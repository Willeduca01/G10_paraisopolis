"""Fixtures compartilhadas para os testes automatizados Pytest."""

from collections.abc import Generator
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.rate_limit import login_rate_limiter
from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.enums import PerfilUsuario
from app.models.usuario import Usuario


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    login_rate_limiter.clear_all()

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    login_rate_limiter.clear_all()


@pytest.fixture()
def analista_user(db_session: Session) -> Usuario:
    user = Usuario(
        nome="Carla Mendes",
        email="carla@g10favelas.org",
        senha_hash=hash_password("G10Senha2026"),
        perfil=PerfilUsuario.ANALISTA.value,
        ativo=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def coordenador_user(db_session: Session) -> Usuario:
    user = Usuario(
        nome="Lucas Lima",
        email="lucas@g10favelas.org",
        senha_hash=hash_password("G10Admin2026"),
        perfil=PerfilUsuario.COORDENADOR.value,
        ativo=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def analista_headers(analista_user: Usuario) -> dict[str, str]:
    token = create_access_token(
        subject=str(analista_user.id_usuario),
        perfil=analista_user.perfil,
        email=analista_user.email,
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def coordenador_headers(coordenador_user: Usuario) -> dict[str, str]:
    token = create_access_token(
        subject=str(coordenador_user.id_usuario),
        perfil=coordenador_user.perfil,
        email=coordenador_user.email,
    )
    return {"Authorization": f"Bearer {token}"}
