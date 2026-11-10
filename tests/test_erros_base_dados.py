import pytest
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError, IntegrityError

from app.main import _erro_integridade


@pytest.mark.parametrize(
    "origem",
    [
        Exception(1062, "Duplicate entry"),
        Exception("Duplicate entry for key codigo_procedimento"),
    ],
)
def test_duplicado_mapeia_para_409(origem):
    resposta = _erro_integridade(IntegrityError("INSERT", {}, origem))

    assert isinstance(resposta, JSONResponse)
    assert resposta.status_code == 409


@pytest.mark.parametrize(
    "origem",
    [
        Exception(1451, "Cannot delete parent row"),
        Exception(1452, "Cannot add child row"),
        Exception("FOREIGN KEY constraint failed"),
    ],
)
def test_falha_de_chave_estrangeira_mapeia_para_422(origem):
    resposta = _erro_integridade(IntegrityError("INSERT", {}, origem))

    assert resposta.status_code == 422


@pytest.mark.parametrize(
    "origem",
    [
        Exception(1406, "Data too long for column"),
        Exception("Data too long for column titulo"),
    ],
)
def test_valor_longo_mapeia_para_422(origem):
    resposta = _erro_integridade(DataError("INSERT", {}, origem))

    assert resposta.status_code == 422


def test_data_error_generico_mapeia_para_422():
    resposta = _erro_integridade(DataError("INSERT", {}, Exception("invalid value")))

    assert resposta.status_code == 422


def test_integrity_error_nao_reconhecido_mapeia_para_409():
    resposta = _erro_integridade(
        IntegrityError("INSERT", {}, Exception("integrity rule failed"))
    )

    assert resposta.status_code == 409
