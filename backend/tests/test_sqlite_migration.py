from datetime import datetime

import pytest
from sqlalchemy import URL, create_engine

from app.database.connection import Base
from app.models.agendamento import AgendamentoSala
from app.models.chamado import Chamado
from app.models.sala import Sala
from scripts.migrate_sqlite_to_postgres import migrate, read_sqlite_rows


def test_read_sqlite_rows_preserves_ids_relationships_and_dates(tmp_path):
    source_path = tmp_path / "legacy.db"
    source_engine = create_engine(
        URL.create("sqlite", database=str(source_path))
    )
    Base.metadata.create_all(bind=source_engine)

    start = datetime(2026, 12, 6, 13, 0)
    with source_engine.begin() as connection:
        connection.execute(
            Sala.__table__.insert(),
            {
                "id": 41,
                "nome": "Sala de origem",
                "qr_code": "legacy-41",
                "tipo": "laboratorio",
                "capacidade": 20,
                "status": "disponivel",
            },
        )
        connection.execute(
            Chamado.__table__.insert(),
            {
                "id": 52,
                "sala_id": 41,
                "categoria": "internet",
                "responsavel": "ti",
                "status": "em_atendimento",
                "created_at": start,
                "updated_at": start,
            },
        )
        connection.execute(
            AgendamentoSala.__table__.insert(),
            {
                "id": 63,
                "sala_id": 41,
                "titulo": "Aula",
                "inicio": start,
                "fim": datetime(2026, 12, 6, 15, 0),
                "status": "confirmado",
                "created_at": start,
                "updated_at": start,
            },
        )
    source_engine.dispose()
    original_bytes = source_path.read_bytes()

    rows = read_sqlite_rows(source_path)

    assert rows["salas"][0]["id"] == 41
    assert rows["chamados"][0]["sala_id"] == 41
    assert datetime.fromisoformat(rows["chamados"][0]["created_at"]) == start
    assert rows["agendamentos_sala"][0]["id"] == 63
    assert source_path.read_bytes() == original_bytes


def test_migration_refuses_non_postgresql_target_before_source_access(tmp_path):
    with pytest.raises(ValueError, match="PostgreSQL"):
        migrate(tmp_path / "missing.db", "sqlite:///not-a-target.db")
