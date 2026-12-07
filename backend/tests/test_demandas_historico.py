"""Testes RF02 (demanda + histórico inicial), RF03 (transições imutáveis + concluido_em) e RF04."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.historico_status import HistoricoStatus
from app.models.usuario import Usuario


def test_fluxo_completo_demanda_historico_imutavel_e_concluido_em(
    client: TestClient,
    db_session: Session,
    analista_user: Usuario,
    analista_headers: dict[str, str],
) -> None:
    # 1. Criar empreendedor e demanda inicial
    resp_emp = client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Renata Gomes",
            "telefone_whatsapp": "11944443333",
            "setor_atividade": "Moda",
        },
    )
    assert resp_emp.status_code == 201
    emp_id = resp_emp.json()["id_empreendedor"]

    resp_dem = client.post(
        "/demandas",
        headers=analista_headers,
        json={
            "id_empreendedor": emp_id,
            "categoria": "mentoria",
            "descricao": "Mentoria para expansão de vendas online.",
            "canal_origem": "whatsapp",
            "observacao": "Primeiro contato via WhatsApp.",
        },
    )
    assert resp_dem.status_code == 201
    demanda = resp_dem.json()
    demanda_id = demanda["id_demanda"]

    assert demanda["status_atual"] == "recebido"
    assert demanda["id_responsavel"] == str(analista_user.id_usuario)
    assert demanda["concluido_em"] is None
    assert len(demanda["historico"]) == 1
    assert demanda["historico"][0]["status_anterior"] is None
    assert demanda["historico"][0]["status_novo"] == "recebido"

    # 2. Avançar para em_analise, encaminhado e concluido
    for novo_status, obs in [
        ("em_analise", "Documentação em revisão."),
        ("encaminhado", "Encaminhada para mentora parceira."),
        ("concluido", "Atendimento finalizado com sucesso."),
    ]:
        r_upd = client.patch(
            f"/demandas/{demanda_id}/status",
            headers=analista_headers,
            json={"status_novo": novo_status, "observacao": obs},
        )
        assert r_upd.status_code == 200
        body = r_upd.json()
        assert body["status_atual"] == novo_status
        if novo_status == "concluido":
            assert body["concluido_em"] is not None
        else:
            assert body["concluido_em"] is None

    # 3. Consultar perfil consolidado (linha do tempo ordenada do mais recente para o mais antigo)
    resp_perfil = client.get(f"/empreendedores/{emp_id}", headers=analista_headers)
    assert resp_perfil.status_code == 200
    timeline = resp_perfil.json()["linha_do_tempo"]
    assert len(timeline) == 4
    assert [ev["status_novo"] for ev in timeline] == [
        "concluido",
        "encaminhado",
        "em_analise",
        "recebido",
    ]

    # Verificar ordenação estritamente decrescente
    timestamps = [ev["registrado_em"] for ev in timeline]
    assert timestamps == sorted(timestamps, reverse=True)

    # 4. Verificar imutabilidade estrita de HistoricoStatus no ORM
    hist_row = db_session.query(HistoricoStatus).first()
    assert hist_row is not None
    hist_row.observacao = "Tentativa de alteração"
    with pytest.raises(ValueError, match="estritamente imutável"):
        db_session.flush()
    db_session.rollback()

    db_session.delete(hist_row)
    with pytest.raises(ValueError, match="estritamente imutável"):
        db_session.flush()
    db_session.rollback()


def test_cadastro_integrado_rollback_em_duplicidade(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    payload = {
        "empreendedor": {
            "nome_completo": "Luciana Prado",
            "telefone_whatsapp": "11912345678",
            "setor_atividade": "Estética",
        },
        "demanda": {
            "categoria": "capacitacao",
            "descricao": "Curso de gestão financeira básica.",
            "canal_origem": "presencial",
        },
    }
    first = client.post("/demandas/completa", headers=analista_headers, json=payload)
    assert first.status_code == 201

    second = client.post("/demandas/completa", headers=analista_headers, json=payload)
    assert second.status_code == 409
    assert second.json()["empreendedor_existente"]["telefone_whatsapp"] == "11912345678"
