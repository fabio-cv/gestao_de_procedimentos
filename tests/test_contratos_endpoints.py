from datetime import date
import re

from sqlalchemy import select

from app.models.estado_concurso_model import EstadoConcurso


def criar_concurso(client, payload):
    resposta = client.post("/concursos", json=payload)
    assert resposta.status_code == 201
    return resposta.json()


def test_listagem_concursos_vazia_devolve_paginacao_consistente(client):
    resposta = client.get("/concursos")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "items": [],
        "total": 0,
        "limit": 100,
        "offset": 0,
        "has_next": False,
        "next_offset": None,
    }


def test_listagem_concursos_devolve_metadados_e_ordem_paginada(
    client, concurso_payload
):
    codigos = []
    for numero in range(1, 4):
        payload = {
            **concurso_payload,
            "codigo_procedimento": f"CP-2026-{numero:03d}",
            "titulo": f"Concurso {numero}",
        }
        codigos.append(criar_concurso(client, payload)["codigo_procedimento"])

    primeira = client.get("/concursos", params={"limit": 2, "offset": 0})
    segunda = client.get("/concursos", params={"limit": 2, "offset": 2})

    assert primeira.status_code == segunda.status_code == 200
    assert primeira.json()["total"] == 3
    assert primeira.json()["limit"] == 2
    assert primeira.json()["offset"] == 0
    assert primeira.json()["has_next"] is True
    assert primeira.json()["next_offset"] == 2
    codigos_primeira_pagina = [
        item["codigo_procedimento"] for item in primeira.json()["items"]
    ]
    assert codigos_primeira_pagina == codigos[::-1][:2]
    assert segunda.json()["total"] == 3
    assert segunda.json()["has_next"] is False
    assert segunda.json()["next_offset"] is None
    codigos_segunda_pagina = [
        item["codigo_procedimento"] for item in segunda.json()["items"]
    ]
    assert codigos_segunda_pagina == codigos[:1]


def test_listagem_concursos_rejeita_limites_invalidos(client):
    for parametros in (
        {"limit": 0},
        {"limit": 501},
        {"offset": -1},
    ):
        resposta = client.get("/concursos", params=parametros)
        assert resposta.status_code == 422


def test_codigos_gerados_usam_prefixo_ano_e_numero_valido(client):
    ano = date.today().year
    for tipo, prefixo in (
        ("Concurso Público", "CP"),
        ("Concurso Restrito", "CR"),
        ("Ajuste Direto", "AD"),
    ):
        resposta = client.post(
            "/concursos",
            json={
                "titulo": f"Procedimento {prefixo}",
                "tipo_procedimento": tipo,
                "data_publicacao": f"{ano}-01-01",
            },
        )

        assert resposta.status_code == 201
        codigo = resposta.json()["codigo_procedimento"]
        correspondencia = re.fullmatch(r"([A-Z]{2})-(\d{2})-(\d{1,3})", codigo)
        assert correspondencia is not None
        assert correspondencia.group(1) == prefixo
        assert correspondencia.group(2) == f"{ano % 100:02d}"
        assert 1 <= int(correspondencia.group(3)) <= 999


def test_contagem_reflete_estado_atual_e_zeros(client, concurso_payload):
    inicial = criar_concurso(client, concurso_payload)
    em_ato = criar_concurso(
        client,
        {**concurso_payload, "codigo_procedimento": "CP-2026-002"},
    )
    ato = client.post(
        "/estado_concursos",
        json={
            "id_concurso": em_ato["id_concurso"],
            "tipo_estado": "Ato Público",
            "data_ato_publico": "2026-11-10T09:00:00",
        },
    )
    assert ato.status_code == 201

    resposta = client.get("/concursos/estados/count")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "inicial": 1,
        "atoPublico": 1,
        "analisePropostas": 0,
        "adjudicacao": 0,
    }
    assert inicial["estado_atual"] == "Inicial"


def test_endpoints_de_estado_devolvem_listas_vazias_ou_404_esperado(
    client, concurso_payload
):
    assert client.get("/estado_concursos").json() == []
    assert client.get(
        "/concursos/estado", params={"tipo_estado": "Adjudicação"}
    ).json() == []
    assert client.get("/estado_concursos/99999/historico").status_code == 404
    assert client.get("/estado_concursos/99999").status_code == 404
    payload_anexos = {
        "anexos": [
            {"nome_anexo": "Edital", "caminho_anexo": "/docs/edital.pdf"}
        ]
    }
    assert client.put(
        "/estado_concursos/99999", json=payload_anexos
    ).status_code == 404

    concurso = criar_concurso(client, concurso_payload)
    with client.app.state.testing_session() as db:
        estado = db.scalar(
            select(EstadoConcurso).where(
                EstadoConcurso.id_concurso == concurso["id_concurso"]
            )
        )
        assert estado is not None
        db.delete(estado)
        db.commit()

    assert client.get(
        f"/estado_concursos/{concurso['id_concurso']}/historico"
    ).json() == []
