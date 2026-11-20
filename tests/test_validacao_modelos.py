from datetime import datetime

import pytest
from pydantic import ValidationError

from app.routes.concurso_routes import AnexoCreate, ConcursoCreate, ConcursoUpdate
from app.routes.estado_concurso_routes import (
    AnexoCreate as AnexoEstadoCreate,
    EstadoConcursoCreate,
)


@pytest.fixture
def concurso_valido():
    return {
        "codigo_procedimento": "CP-2026-002",
        "titulo": "Concurso para aquisição",
        "tipo_procedimento": "Concurso Público",
        "data_publicacao": "2026-11-10",
    }


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("codigo_procedimento", ""),
        ("codigo_procedimento", "C" * 31),
        ("titulo", ""),
        ("titulo", "T" * 256),
    ],
)
def test_concurso_rejeita_campos_vazios_ou_acima_do_limite(
    concurso_valido, campo, valor
):
    dados = {**concurso_valido, campo: valor}

    with pytest.raises(ValidationError):
        ConcursoCreate.model_validate(dados)


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("nome_anexo", ""),
        ("nome_anexo", "N" * 101),
        ("caminho_anexo", ""),
        ("caminho_anexo", "P" * 256),
    ],
)
def test_anexo_rejeita_campos_vazios_ou_acima_do_limite(campo, valor):
    dados = {"nome_anexo": "Edital", "caminho_anexo": "/docs/edital.pdf"}

    with pytest.raises(ValidationError):
        AnexoCreate.model_validate({**dados, campo: valor})


@pytest.mark.parametrize(
    "caminho",
    [
        "../segredo.pdf",
        "/docs/../segredo.pdf",
        "/docs/%2e%2e/segredo.pdf",
        r"..\segredo.pdf",
        "https://outro-dominio.example/ficheiro.pdf",
        "//outro-dominio.example/ficheiro.pdf",
    ],
)
def test_anexos_rejeitam_travessia_e_urls_externas(caminho):
    dados = {"nome_anexo": "Edital", "caminho_anexo": caminho}

    with pytest.raises(ValidationError):
        AnexoCreate.model_validate(dados)
    with pytest.raises(ValidationError):
        AnexoEstadoCreate.model_validate(dados)


def test_anexo_aceita_caminho_interno():
    anexo = AnexoCreate.model_validate(
        {"nome_anexo": "Edital", "caminho_anexo": "/docs/edital.pdf"}
    )

    assert anexo.caminho_anexo == "/docs/edital.pdf"


def test_enums_rejeitam_valores_desconhecidos(concurso_valido):
    with pytest.raises(ValidationError):
        ConcursoCreate.model_validate(
            {**concurso_valido, "tipo_procedimento": "Procedimento inválido"}
        )

    with pytest.raises(ValidationError):
        EstadoConcursoCreate.model_validate(
            {"id_concurso": 1, "tipo_estado": "Estado inválido"}
        )


def test_data_ato_publico_e_obrigatoria_apenas_para_ato_publico():
    with pytest.raises(ValidationError):
        EstadoConcursoCreate.model_validate(
            {"id_concurso": 1, "tipo_estado": "Ato Público"}
        )

    with pytest.raises(ValidationError):
        EstadoConcursoCreate.model_validate(
            {
                "id_concurso": 1,
                "tipo_estado": "Análise de Propostas",
                "data_ato_publico": "2026-11-10T09:00:00",
            }
        )

    ato_publico = EstadoConcursoCreate.model_validate(
        {
            "id_concurso": 1,
            "tipo_estado": "Ato Público",
            "data_ato_publico": "2026-11-10T09:00:00",
        }
    )
    outro_estado = EstadoConcursoCreate.model_validate(
        {"id_concurso": 1, "tipo_estado": "Inicial"}
    )

    assert ato_publico.data_ato_publico == datetime(2026, 11, 10, 9, 0)
    assert outro_estado.data_ato_publico is None


def test_modelos_create_e_update_aceitam_campos_nos_limites(concurso_valido):
    ConcursoCreate.model_validate(concurso_valido)
    ConcursoUpdate.model_validate(concurso_valido)
    AnexoCreate.model_validate(
        {"nome_anexo": "N" * 100, "caminho_anexo": "P" * 255}
    )
