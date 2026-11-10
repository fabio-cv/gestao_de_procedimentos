from app.models.estado_concurso_model import EstadoConcurso
from sqlalchemy import select


def criar_concurso(client, payload):
    response = client.post("/concursos", json=payload)
    assert response.status_code == 201
    return response.json()


def criar_estado(client, id_concurso, tipo_estado, **extra):
    return client.post(
        "/estado_concursos",
        json={"id_concurso": id_concurso, "tipo_estado": tipo_estado, **extra},
    )


def test_nao_permite_repetir_tipo_estado_no_mesmo_concurso(
    client, concurso_payload
):
    concurso = criar_concurso(client, concurso_payload)

    response = criar_estado(client, concurso["id_concurso"], "Inicial")

    assert response.status_code == 409


def test_criar_estado_de_concurso_inexistente_devolve_404(client):
    response = criar_estado(client, 99999, "Inicial")

    assert response.status_code == 404


def test_data_ato_publico_obrigatoria_apenas_no_estado_ato_publico(
    client, concurso_payload
):
    concurso = criar_concurso(client, concurso_payload)
    id_concurso = concurso["id_concurso"]

    sem_data = criar_estado(client, id_concurso, "Ato Público")
    data_em_estado_incompativel = criar_estado(
        client,
        id_concurso,
        "Análise de Propostas",
        data_ato_publico="2026-11-10T09:00:00",
    )
    com_data = criar_estado(
        client,
        id_concurso,
        "Ato Público",
        data_ato_publico="2026-11-10T09:00:00",
    )

    assert sem_data.status_code == 422
    assert data_em_estado_incompativel.status_code == 422
    assert com_data.status_code == 201


def test_put_estado_acrescenta_anexos_e_rejeita_lista_vazia(
    client, concurso_payload
):
    concurso = criar_concurso(
        client,
        {
            **concurso_payload,
            "anexos": [
                {"nome_anexo": "Inicial", "caminho_anexo": "/docs/inicial.pdf"}
            ],
        },
    )
    estado = client.get(f"/estado_concursos/{concurso['id_concurso']}").json()
    id_estado = estado["id_estado"]

    vazio = client.put(f"/estado_concursos/{id_estado}", json={"anexos": []})
    append = client.put(
        f"/estado_concursos/{id_estado}",
        json={
            "anexos": [
                {"nome_anexo": "Adenda", "caminho_anexo": "/docs/adenda.pdf"}
            ]
        },
    )

    assert vazio.status_code == 422
    assert append.status_code == 200
    assert {anexo["nome_anexo"] for anexo in append.json()["anexos"]} == {
        "Inicial",
        "Adenda",
    }


def test_get_estado_retorna_estado_mais_recente_e_historico_ordenado(
    client, concurso_payload
):
    concurso = criar_concurso(client, concurso_payload)
    id_concurso = concurso["id_concurso"]
    criado_ato = criar_estado(
        client,
        id_concurso,
        "Ato Público",
        data_ato_publico="2026-11-10T09:00:00",
    )
    criado_analise = criar_estado(client, id_concurso, "Análise de Propostas")
    assert criado_ato.status_code == criado_analise.status_code == 201

    atual = client.get(f"/estado_concursos/{id_concurso}")
    historico = client.get(f"/estado_concursos/{id_concurso}/historico")

    assert atual.status_code == 200
    assert atual.json()["id_estado"] == criado_analise.json()["id_estado"]
    assert [estado["tipo_estado"] for estado in historico.json()] == [
        "Inicial",
        "Ato Público",
        "Análise de Propostas",
    ]
    assert [estado["id_estado"] for estado in historico.json()] == sorted(
        estado["id_estado"] for estado in historico.json()
    )


def test_filtro_concursos_usa_apenas_estado_atual(client, concurso_payload):
    concurso = criar_concurso(client, concurso_payload)
    id_concurso = concurso["id_concurso"]
    ato_publico = criar_estado(
        client,
        id_concurso,
        "Ato Público",
        data_ato_publico="2026-11-10T09:00:00",
    )
    analise = criar_estado(client, id_concurso, "Análise de Propostas")
    assert ato_publico.status_code == analise.status_code == 201

    filtro_inicial = client.get(
        "/concursos/estado", params={"tipo_estado": "Inicial"}
    )
    filtro_analise = client.get(
        "/concursos/estado", params={"tipo_estado": "Análise de Propostas"}
    )

    assert filtro_inicial.status_code == filtro_analise.status_code == 200
    assert all(
        item["codigo_procedimento"] != concurso_payload["codigo_procedimento"]
        for item in filtro_inicial.json()
    )
    encontrados = [
        item["codigo_procedimento"] for item in filtro_analise.json()
    ]
    assert encontrados.count(concurso_payload["codigo_procedimento"]) == 1
    assert filtro_analise.json()[encontrados.index(concurso_payload["codigo_procedimento"])][
        "tipo_estado"
    ] == "Análise de Propostas"


def test_get_concurso_sem_estados_devolve_404_com_mensagem(client, concurso_payload):
    concurso = criar_concurso(client, concurso_payload)
    id_concurso = concurso["id_concurso"]

    with client.app.state.testing_session() as db:
        estado_inicial = db.scalar(
            select(EstadoConcurso).where(
                EstadoConcurso.id_concurso == id_concurso
            )
        )
        assert estado_inicial is not None
        db.delete(estado_inicial)
        db.commit()

    response = client.get(f"/estado_concursos/{id_concurso}")

    assert response.status_code == 404
    assert "ainda não tem estados" in response.json()["detail"].lower()
