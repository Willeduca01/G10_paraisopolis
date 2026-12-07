"""Testes de segurança OWASP: anti-XSS, anti-SQLi, cabeçalhos HTTP e erros sanitizados."""

from fastapi.testclient import TestClient


def test_rejeita_payloads_xss_em_empreendedor_e_demanda(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    resp_xss_emp = client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "<script>alert('xss')</script>",
            "telefone_whatsapp": "11911112222",
            "setor_atividade": "Alimentação",
        },
    )
    assert resp_xss_emp.status_code == 422

    resp_xss_img = client.post(
        "/demandas/completa",
        headers=analista_headers,
        json={
            "empreendedor": {
                "nome_completo": "Empreendedor Seguro",
                "telefone_whatsapp": "11911113333",
                "setor_atividade": "Serviços",
            },
            "demanda": {
                "categoria": "mentoria",
                "descricao": "Descrição com <img src=x onerror=alert(1)> injetado",
                "canal_origem": "presencial",
            },
        },
    )
    assert resp_xss_img.status_code == 422


def test_resistencia_sql_injection_na_busca(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Ana Segura",
            "telefone_whatsapp": "11900001111",
            "setor_atividade": "Comércio",
        },
    )

    sqli_payload = "' OR '1'='1'; DROP TABLE empreendedores; --"
    resp = client.get(
        "/empreendedores",
        params={"q": sqli_payload},
        headers=analista_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["total"] == 0

    # Confirma que a tabela continua íntegra após a tentativa de SQLi
    resp_after = client.get(
        "/empreendedores",
        params={"q": "Ana Segura"},
        headers=analista_headers,
    )
    assert resp_after.status_code == 200
    assert resp_after.json()["total"] == 1


def test_headers_seguranca_owasp_e_erros_sem_stack_trace(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert "Content-Security-Policy" in resp.headers
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]

    resp_404 = client.get(
        "/empreendedores/00000000-0000-0000-0000-000000000000",
        headers=analista_headers,
    )
    assert resp_404.status_code == 404
    body = resp_404.json()
    assert "Traceback" not in str(body)
    assert "sqlalchemy" not in str(body).lower()
