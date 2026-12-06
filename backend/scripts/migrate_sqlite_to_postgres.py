"""Copy SQLite records into an already-migrated, empty PostgreSQL database."""

import argparse
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import DateTime, create_engine, inspect, select, text
from sqlalchemy.engine import make_url

from app.database.connection import DATABASE_URL
from app.models.agendamento import AgendamentoSala
from app.models.chamado import Chamado
from app.models.sala import Sala

TABLE_ORDER = ("salas", "chamados", "agendamentos_sala")
DEFAULTS = {
    "salas": {"tipo": "laboratorio", "capacidade": 0, "status": "disponivel"},
    "chamados": {"responsavel": "suporte", "status": "aberto"},
    "agendamentos_sala": {"status": "confirmado"},
}
BASE_DIR = Path(__file__).resolve().parents[1]


def read_sqlite_rows(sqlite_path: Path) -> dict[str, list[dict[str, Any]]]:
    if not sqlite_path.is_file():
        raise FileNotFoundError(f"Banco SQLite não encontrado: {sqlite_path}")

    source_uri = sqlite_path.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(source_uri, uri=True) as source:
        source.row_factory = sqlite3.Row
        tables = {
            row["name"]
            for row in source.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        missing_tables = set(TABLE_ORDER) - tables
        if missing_tables:
            raise ValueError(f"Tabelas ausentes no SQLite: {sorted(missing_tables)}")

        invalid_foreign_keys = list(source.execute("PRAGMA foreign_key_check"))
        if invalid_foreign_keys:
            raise ValueError("O SQLite contém registros com chaves estrangeiras inválidas.")

        return {
            table_name: [
                dict(row)
                for row in source.execute(f'SELECT * FROM "{table_name}" ORDER BY id')
            ]
            for table_name in TABLE_ORDER
        }


def migrate(sqlite_path: Path, database_url: str = DATABASE_URL) -> dict[str, int]:
    if make_url(database_url).get_backend_name() != "postgresql":
        raise ValueError("DATABASE_URL deve apontar para PostgreSQL.")

    rows_by_table = read_sqlite_rows(sqlite_path)
    target_tables = {
        "salas": Sala.__table__,
        "chamados": Chamado.__table__,
        "agendamentos_sala": AgendamentoSala.__table__,
    }
    engine = create_engine(database_url, pool_pre_ping=True)
    try:
        with engine.begin() as connection:
            actual_tables = set(inspect(connection).get_table_names())
            missing_tables = set(TABLE_ORDER) - actual_tables
            if missing_tables:
                raise ValueError(
                    "Execute 'alembic upgrade head' antes de importar os dados; "
                    f"tabelas ausentes: {sorted(missing_tables)}"
                )

            existing_counts = {
                name: connection.execute(
                    select(text("count(*)")).select_from(target_tables[name])
                ).scalar_one()
                for name in TABLE_ORDER
            }
            if any(existing_counts.values()):
                raise ValueError(
                    "Importação cancelada: o PostgreSQL de destino não está vazio. "
                    "Nenhum registro foi alterado."
                )

            for table_name in TABLE_ORDER:
                target = target_tables[table_name]
                target_columns = set(target.columns.keys())
                records = []
                for source_row in rows_by_table[table_name]:
                    record = {
                        name: value
                        for name, value in source_row.items()
                        if name in target_columns
                    }
                    for column_name, value in DEFAULTS[table_name].items():
                        if column_name not in record and column_name in target_columns:
                            record[column_name] = value
                    for column in target.columns:
                        if column.name not in record and not column.nullable:
                            missing_required_default = (
                                not column.primary_key
                                and column.default is None
                                and column.server_default is None
                            )
                            if missing_required_default:
                                raise ValueError(
                                    f"Campo obrigatório sem valor na origem: "
                                    f"{table_name}.{column.name}"
                                )
                        if column.name in record and isinstance(column.type, DateTime):
                            value = record[column.name]
                            if isinstance(value, str):
                                record[column.name] = datetime.fromisoformat(value)
                    records.append(record)

                if records:
                    connection.execute(target.insert(), records)

            imported_counts = {
                name: connection.execute(
                    select(text("count(*)")).select_from(target_tables[name])
                ).scalar_one()
                for name in TABLE_ORDER
            }
            source_counts = {name: len(rows_by_table[name]) for name in TABLE_ORDER}
            if imported_counts != source_counts:
                raise RuntimeError(
                    f"Contagens divergentes após importação: origem={source_counts}, "
                    f"destino={imported_counts}"
                )

            for table_name in TABLE_ORDER:
                connection.execute(
                    text(
                        f"SELECT setval(pg_get_serial_sequence('{table_name}', 'id'), "
                        f"GREATEST(COALESCE(MAX(id), 1), 1), MAX(id) IS NOT NULL) "
                        f"FROM {table_name}"
                    )
                )
    finally:
        engine.dispose()

    return source_counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sqlite",
        type=Path,
        default=BASE_DIR / "qr_sala.db",
        help="arquivo SQLite de origem (padrão: backend/qr_sala.db)",
    )
    args = parser.parse_args()

    counts = migrate(args.sqlite)
    print("Importação concluída; o SQLite de origem permaneceu somente para leitura.")
    for table_name, count in counts.items():
        print(f"{table_name}: {count} registro(s)")


if __name__ == "__main__":
    main()
