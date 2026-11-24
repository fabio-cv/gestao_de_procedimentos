# Define base de dadso de teste
# OBS.: Definir antes de todos os imports  para que engine
# do módulo nunca se conecte ao banco de dados 
# configurado pelo desenvolvedor durante a execução de testes.
import os
os.environ["DB_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["DEBUG"] = "false"

import sys
from pathlib import Path

# carrega src para que os imports funcionem corretamente durante a execução de testes
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import Base, get_db
from app.main import app
from app.models import anexo_model, concurso_model, estado_concurso_model  # noqa: F401


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False)
    app.state.testing_session = TestingSession

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    del app.state.testing_session
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def concurso_payload():
    return {
        "codigo_procedimento": "CP-2026-001",
        "titulo": "Aquisição de equipamento",
        "tipo_procedimento": "Concurso Público",
        "data_publicacao": "2026-11-10",
    }
