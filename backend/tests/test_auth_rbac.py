"""Testes de autenticação JWT, expiração, RBAC (analista vs coordenador), rate limit e Bcrypt."""

from datetime import timedelta
from fastapi.testclient import TestClient

from app.core.security import create_access_token, verify_password
from app.models.usuario import Usuario


def test_login_sucesso_e_verificacao_bcrypt(
    client: TestClient, analista_user: Usuario
) -> None:
    assert analista_user.senha_hash != "G10Senha2026"
    assert analista_user.senha_hash.startswith("$2b$12$")
    assert verify_password("G10Senha2026", analista_user.senha_hash)

    resp = client.post(
        "/auth/login",
        json={"email": "carla@g10favelas.org", "senha": "G10Senha2026"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 3600
    assert body["usuario"]["email"] == "carla@g10favelas.org"
    assert body["usuario"]["perfil"] == "analista"
    assert "senha_hash" not in body["usuario"]


def test_login_credenciais_invalidas_mensagem_generica(
    client: TestClient, analista_user: Usuario
) -> None:
    resp_wrong_pass = client.post(
        "/auth/login",
        json={"email": "carla@g10favelas.org", "senha": "SenhaErrada"},
    )
    resp_unknown_email = client.post(
        "/auth/login",
        json={"email": "naoexiste@g10favelas.org", "senha": "QualquerSenha"},
    )

    assert resp_wrong_pass.status_code == 401
    assert resp_unknown_email.status_code == 401
    assert resp_wrong_pass.json()["detail"] == "Credenciais inválidas"
    assert resp_unknown_email.json()["detail"] == "Credenciais inválidas"


def test_rotas_protegidas_sem_token_ou_token_expirado(
    client: TestClient, analista_user: Usuario
) -> None:
    resp_no_token = client.get("/demandas")
    assert resp_no_token.status_code == 401

    resp_invalid = client.get(
        "/demandas",
        headers={"Authorization": "Bearer token.invalido.aqui"},
    )
    assert resp_invalid.status_code == 401

    expired_token = create_access_token(
        subject=str(analista_user.id_usuario),
        perfil=analista_user.perfil,
        email=analista_user.email,
        expires_delta=timedelta(minutes=-5),
    )
    resp_expired = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )
    assert resp_expired.status_code == 401


def test_rbac_analista_bloqueado_coordenador_permitido(
    client: TestClient,
    analista_headers: dict[str, str],
    coordenador_headers: dict[str, str],
) -> None:
    resp_analista_list = client.get("/usuarios", headers=analista_headers)
    assert resp_analista_list.status_code == 403

    resp_analista_create = client.post(
        "/usuarios",
        headers=analista_headers,
        json={
            "nome": "Novo Usuário",
            "email": "novo@g10favelas.org",
            "senha": "SenhaForte2026",
            "perfil": "analista",
        },
    )
    assert resp_analista_create.status_code == 403

    resp_coord_list = client.get("/usuarios", headers=coordenador_headers)
    assert resp_coord_list.status_code == 200
    assert resp_coord_list.json()["total"] >= 1

    resp_coord_create = client.post(
        "/usuarios",
        headers=coordenador_headers,
        json={
            "nome": "Marina Souza",
            "email": "marina@g10favelas.org",
            "senha": "SenhaForte2026",
            "perfil": "analista",
        },
    )
    assert resp_coord_create.status_code == 201
    assert resp_coord_create.json()["email"] == "marina@g10favelas.org"


def test_rate_limit_bloqueia_apos_5_tentativas_falhas(
    client: TestClient, analista_user: Usuario
) -> None:
    for attempt in range(1, 5):
        resp = client.post(
            "/auth/login",
            json={"email": "carla@g10favelas.org", "senha": f"Errada{attempt}"},
        )
        assert resp.status_code == 401

    resp_5 = client.post(
        "/auth/login",
        json={"email": "carla@g10favelas.org", "senha": "Errada5"},
    )
    assert resp_5.status_code == 429

    resp_6_valid = client.post(
        "/auth/login",
        json={"email": "carla@g10favelas.org", "senha": "G10Senha2026"},
    )
    assert resp_6_valid.status_code == 429
    assert "Retry-After" in resp_6_valid.headers
