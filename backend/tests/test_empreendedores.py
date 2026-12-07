"""Testes RF01 (cadastro único + bloqueio 409 com/sem máscara) e RF04 (busca)."""

from fastapi.testclient import TestClient


def test_cadastro_empreendedor_normaliza_e_bloqueia_duplicidade_com_e_sem_mascara(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    resp_create = client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Juliana Ferreira",
            "telefone_whatsapp": "(11) 98888-7777",
            "documento_cpf_cnpj": "111.222.333-44",
            "nome_negocio": "Salão da Ju",
            "setor_atividade": "Beleza",
            "bairro_territorio": "Paraisópolis",
        },
    )
    assert resp_create.status_code == 201
    data = resp_create.json()
    assert data["telefone_whatsapp"] == "11988887777"
    assert data["documento_cpf_cnpj"] == "11122233344"

    # Duplicidade sem máscara
    resp_dup_unmasked = client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Outra Pessoa",
            "telefone_whatsapp": "11988887777",
            "setor_atividade": "Comércio",
        },
    )
    assert resp_dup_unmasked.status_code == 409
    dup_body = resp_dup_unmasked.json()
    assert dup_body["campo_duplicado"] == "telefone_whatsapp"
    assert dup_body["empreendedor_existente"]["id_empreendedor"] == data["id_empreendedor"]

    # Duplicidade com máscara diferente
    resp_dup_masked = client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Outra Pessoa",
            "telefone_whatsapp": "(11) 98888.7777",
            "setor_atividade": "Comércio",
        },
    )
    assert resp_dup_masked.status_code == 409
    assert resp_dup_masked.json()["empreendedor_existente"]["nome_completo"] == "Juliana Ferreira"

    # Duplicidade por CPF/CNPJ
    resp_dup_doc = client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Terceira Pessoa",
            "telefone_whatsapp": "11977776666",
            "documento_cpf_cnpj": "11122233344",
            "setor_atividade": "Serviços",
        },
    )
    assert resp_dup_doc.status_code == 409
    assert resp_dup_doc.json()["campo_duplicado"] == "documento_cpf_cnpj"


def test_busca_empreendedor_por_nome_case_insensitive_e_telefone_formatado(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    client.post(
        "/empreendedores",
        headers=analista_headers,
        json={
            "nome_completo": "Marcos Antônio da Silva",
            "telefone_whatsapp": "11955554444",
            "setor_atividade": "Alimentação",
        },
    )

    resp_name = client.get(
        "/empreendedores?q=marcos antônio",
        headers=analista_headers,
    )
    assert resp_name.status_code == 200
    assert resp_name.json()["total"] == 1
    assert resp_name.json()["items"][0]["telefone_whatsapp"] == "11955554444"

    resp_phone_masked = client.get(
        "/empreendedores?q=(11) 95555-4444",
        headers=analista_headers,
    )
    assert resp_phone_masked.status_code == 200
    assert resp_phone_masked.json()["total"] == 1


def test_impede_exclusao_fisica_empreendedor_com_demanda(
    client: TestClient, analista_headers: dict[str, str]
) -> None:
    resp = client.post(
        "/demandas/completa",
        headers=analista_headers,
        json={
            "empreendedor": {
                "nome_completo": "Bruno Almeida",
                "telefone_whatsapp": "11933332222",
                "setor_atividade": "Construção",
            },
            "demanda": {
                "categoria": "regularizacao",
                "descricao": "Abertura de MEI para prestação de serviços.",
                "canal_origem": "presencial",
            },
        },
    )
    assert resp.status_code == 201
    emp_id = resp.json()["empreendedor"]["id_empreendedor"]

    resp_delete = client.delete(f"/empreendedores/{emp_id}", headers=analista_headers)
    assert resp_delete.status_code == 409
