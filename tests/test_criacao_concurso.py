from sqlalchemy import func, select

from app.models.anexo_model import Anexo
from app.models.concurso_model import Concurso
from app.models.estado_concurso_model import EstadoConcurso, TipoEstado


def test_cria_concurso_estado_inicial_e_associa_anexos(
    client, concurso_payload
):
    payload = {
        **concurso_payload,
        "anexos": [
            {"nome_anexo": "Caderno de encargos", "caminho_anexo": "/docs/encargos.pdf"},
            {"nome_anexo": "Anúncio", "caminho_anexo": "/docs/anuncio.pdf"},
        ],
    }

    response = client.post("/concursos", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["estado_atual"] == "Inicial"
    assert len(body["anexos"]) == 2
    assert {anexo["nome_anexo"] for anexo in body["anexos"]} == {
        "Caderno de encargos",
        "Anúncio",
    }


def test_cria_concurso_sem_anexos(client, concurso_payload):
    response = client.post("/concursos", json=concurso_payload)

    assert response.status_code == 201
    assert response.json()["estado_atual"] == "Inicial"
    assert response.json()["anexos"] == []


def test_criacao_grava_estado_inicial_sem_data_ato_publico(
    client, concurso_payload
):
    response = client.post("/concursos", json=concurso_payload)
    assert response.status_code == 201

    with client.app.state.testing_session() as db:
        concurso = db.scalar(
            select(Concurso).where(
                Concurso.codigo_procedimento
                == concurso_payload["codigo_procedimento"]
            )
        )
        assert concurso is not None
        assert concurso.estado_atual == TipoEstado.INICIAL
        assert len(concurso.estados) == 1
        assert concurso.estados[0].tipo_estado == TipoEstado.INICIAL
        assert concurso.estados[0].data_ato_publico is None


def test_codigo_repetido_devolve_409(client, concurso_payload):
    first = client.post("/concursos", json=concurso_payload)
    second = client.post("/concursos", json=concurso_payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_codigo_inexistente_devolve_404_em_get_put_delete(
    client, concurso_payload
):
    codigo = "NAO-EXISTE"
    update = {
        **concurso_payload,
        "codigo_procedimento": codigo,
        "titulo": "Título atualizado",
    }

    assert client.get(f"/concursos/{codigo}").status_code == 404
    assert client.put(f"/concursos/{codigo}", json=update).status_code == 404
    assert client.delete(f"/concursos/{codigo}").status_code == 404


def test_apagar_concurso_remove_estados_e_anexos(client, concurso_payload):
    payload = {
        **concurso_payload,
        "anexos": [
            {"nome_anexo": "Edital", "caminho_anexo": "/docs/edital.pdf"}
        ],
    }
    created = client.post("/concursos", json=payload)
    assert created.status_code == 201

    deleted = client.delete(f"/concursos/{concurso_payload['codigo_procedimento']}")

    assert deleted.status_code == 204
    with client.app.state.testing_session() as db:
        assert db.scalar(select(func.count()).select_from(Concurso)) == 0
        assert db.scalar(select(func.count()).select_from(EstadoConcurso)) == 0
        assert db.scalar(select(func.count()).select_from(Anexo)) == 0


def test_put_altera_apenas_concurso_e_preserva_estados(
    client, concurso_payload
):
    created = client.post("/concursos", json=concurso_payload)
    assert created.status_code == 201
    before = client.get(f"/concursos/{concurso_payload['codigo_procedimento']}").json()
    update = {
        **concurso_payload,
        "titulo": "Título revisto",
        "data_publicacao": "2026-11-11",
    }

    response = client.put(
        f"/concursos/{concurso_payload['codigo_procedimento']}", json=update
    )

    assert response.status_code == 200
    assert response.json()["titulo"] == "Título revisto"
    assert response.json()["data_publicacao"] == "2026-11-11"
    after = client.get(f"/concursos/{concurso_payload['codigo_procedimento']}").json()
    assert after["estado_atual"] == before["estado_atual"] == "Inicial"
    with client.app.state.testing_session() as db:
        states = list(db.scalars(select(EstadoConcurso)))
        assert len(states) == 1
        assert states[0].tipo_estado == TipoEstado.INICIAL
        assert states[0].data_ato_publico is None
