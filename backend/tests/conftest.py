import os
import uuid
from pathlib import Path

import pytest
from dotenv import dotenv_values
from sqlalchemy import URL
from sqlalchemy.engine import make_url

test_database_url = os.getenv("TEST_DATABASE_URL")
if test_database_url:
    parsed_test_url = make_url(test_database_url)
    if parsed_test_url.get_backend_name() == "postgresql":
        if "test" not in (parsed_test_url.database or "").lower():
            raise RuntimeError(
                "TEST_DATABASE_URL PostgreSQL deve usar um banco cujo nome contenha 'test'."
            )
    project_database_url = os.getenv("DATABASE_URL") or dotenv_values(
        Path(__file__).resolve().parents[1] / ".env"
    ).get("DATABASE_URL")
    if project_database_url:
        parsed_project_url = make_url(project_database_url)
        if (
            parsed_project_url.get_backend_name(),
            parsed_project_url.host,
            parsed_project_url.port,
            parsed_project_url.database,
        ) == (
            parsed_test_url.get_backend_name(),
            parsed_test_url.host,
            parsed_test_url.port,
            parsed_test_url.database,
        ):
            raise RuntimeError("O banco de teste não pode ser o banco configurado para a aplicação.")
else:
    test_database_path = Path(__file__).resolve().parents[1] / (
        f"test_qr_sala_{uuid.uuid4().hex}.db"
    )
    test_database_url = URL.create("sqlite", database=str(test_database_path)).render_as_string(
        hide_password=False
    )

os.environ["DATABASE_URL"] = test_database_url

from app.database.connection import Base, engine
from app.models.agendamento import AgendamentoSala
from app.models.chamado import Chamado
from app.models.sala import Sala
from app.main import app
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def isolated_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session", autouse=True)
def remove_temporary_database():
    yield
    engine.dispose()
    if "test_database_path" in globals():
        test_database_path.unlink(missing_ok=True)
