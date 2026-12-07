"""Testes RF05: validação matemática dos indicadores operacionais e filtro ?mes=YYYY-MM."""

from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Demanda, Empreendedor, HistoricoStatus, Usuario


def test_indicadores_contadores_taxa_e_tempo_medio_triagem(
    client: TestClient,
    db_session: Session,
    analista_user: Usuario,
    analista_headers: dict[str, str],
) -> None:
    emp = Empreendedor(
        nome_completo="Empreendedor Indicadores",
        telefone_whatsapp="11966665555",
        setor_atividade="Alimentação",
        bairro_territorio="Paraisópolis",
    )
    db_session.add(emp)
    db_session.flush()

    t0 = datetime(2026, 4, 10, 10, 0, tzinfo=timezone.utc)

    # Demanda 1 (Abril/2026): concluido, triagem de 120 minutos (2h)
    d1 = Demanda(
        id_empreendedor=emp.id_empreendedor,
        id_responsavel=analista_user.id_usuario,
        categoria="capacitacao",
        descricao="Demanda 1",
        status_atual="concluido",
        canal_origem="presencial",
        aberto_em=t0,
        concluido_em=t0 + timedelta(days=1),
    )
    # Demanda 2 (Abril/2026): encaminhado, triagem de 240 minutos (4h)
    d2 = Demanda(
        id_empreendedor=emp.id_empreendedor,
        id_responsavel=analista_user.id_usuario,
        categoria="microcredito",
        descricao="Demanda 2",
        status_atual="encaminhado",
        canal_origem="whatsapp",
        aberto_em=t0 + timedelta(hours=1),
    )
    # Demanda 3 (Abril/2026): recebido (sem encaminhamento ainda)
    d3 = Demanda(
        id_empreendedor=emp.id_empreendedor,
        id_responsavel=analista_user.id_usuario,
        categoria="mentoria",
        descricao="Demanda 3",
        status_atual="recebido",
        canal_origem="indicacao",
        aberto_em=t0 + timedelta(hours=2),
    )
    # Demanda 4 (Março/2026): em_analise (deve ser excluída quando ?mes=2026-04)
    t_mar = datetime(2026, 3, 15, 14, 0, tzinfo=timezone.utc)
    d4 = Demanda(
        id_empreendedor=emp.id_empreendedor,
        id_responsavel=analista_user.id_usuario,
        categoria="regularizacao",
        descricao="Demanda Março",
        status_atual="em_analise",
        canal_origem="presencial",
        aberto_em=t_mar,
    )
    db_session.add_all([d1, d2, d3, d4])
    db_session.flush()

    db_session.add_all(
        [
            HistoricoStatus(
                id_demanda=d1.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior=None,
                status_novo="recebido",
                registrado_em=t0,
            ),
            HistoricoStatus(
                id_demanda=d1.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior="recebido",
                status_novo="encaminhado",
                registrado_em=t0 + timedelta(minutes=120),
            ),
            HistoricoStatus(
                id_demanda=d1.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior="encaminhado",
                status_novo="concluido",
                registrado_em=t0 + timedelta(days=1),
            ),
            HistoricoStatus(
                id_demanda=d2.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior=None,
                status_novo="recebido",
                registrado_em=t0 + timedelta(hours=1),
            ),
            HistoricoStatus(
                id_demanda=d2.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior="recebido",
                status_novo="encaminhado",
                registrado_em=t0 + timedelta(hours=1, minutes=240),
            ),
            HistoricoStatus(
                id_demanda=d3.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior=None,
                status_novo="recebido",
                registrado_em=t0 + timedelta(hours=2),
            ),
            HistoricoStatus(
                id_demanda=d4.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior=None,
                status_novo="recebido",
                registrado_em=t_mar,
            ),
            HistoricoStatus(
                id_demanda=d4.id_demanda,
                id_usuario=analista_user.id_usuario,
                status_anterior="recebido",
                status_novo="em_analise",
                registrado_em=t_mar + timedelta(minutes=30),
            ),
        ]
    )
    db_session.commit()

    # Consulta global (4 demandas: 1 concluído -> 25%, média (120+240)/2 = 180 min = 3h)
    resp_all = client.get("/indicadores", headers=analista_headers)
    assert resp_all.status_code == 200
    all_data = resp_all.json()
    assert all_data["total_demandas"] == 4
    assert all_data["por_status"] == {
        "recebido": 1,
        "em_analise": 1,
        "encaminhado": 1,
        "concluido": 1,
    }
    assert all_data["taxa_conclusao_percentual"] == 25.0
    assert all_data["tempo_medio_triagem"]["minutos"] == 180.0
    assert all_data["tempo_medio_triagem"]["horas"] == 3.0
    assert all_data["tempo_medio_triagem"]["amostra_demandas"] == 2

    # Consulta filtrada para 2026-04 (3 demandas: 1 concluído -> 33.33%)
    resp_abr = client.get("/indicadores?mes=2026-04", headers=analista_headers)
    assert resp_abr.status_code == 200
    abr_data = resp_abr.json()
    assert abr_data["mes_filtro"] == "2026-04"
    assert abr_data["total_demandas"] == 3
    assert abr_data["por_status"]["em_analise"] == 0
    assert abr_data["taxa_conclusao_percentual"] == 33.33
    assert abr_data["tempo_medio_triagem"]["minutos"] == 180.0
