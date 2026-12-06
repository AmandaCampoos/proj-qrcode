"""Configuração da conexão com o banco de dados."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./qr_sala.db")

engine_kwargs = {}

if DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, **engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Cria uma sessão com o banco para cada requisição."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def migrate_sqlite_columns() -> None:
    """Adiciona colunas novas em bancos SQLite criados por versões anteriores."""

    if not DATABASE_URL.startswith("sqlite"):
        return

    inspector = inspect(engine)

    with engine.begin() as connection:
        if "salas" in inspector.get_table_names():
            sala_columns = {column["name"] for column in inspector.get_columns("salas")}
            migrations = {
                "tipo": "ALTER TABLE salas ADD COLUMN tipo VARCHAR DEFAULT 'laboratorio' NOT NULL",
                "capacidade": "ALTER TABLE salas ADD COLUMN capacidade INTEGER DEFAULT 0 NOT NULL",
                "status": "ALTER TABLE salas ADD COLUMN status VARCHAR DEFAULT 'disponivel' NOT NULL",
            }
            for column_name, statement in migrations.items():
                if column_name not in sala_columns:
                    connection.execute(text(statement))

        if "chamados" in inspector.get_table_names():
            chamado_columns = {column["name"] for column in inspector.get_columns("chamados")}
            if "responsavel" not in chamado_columns:
                connection.execute(text(
                    "ALTER TABLE chamados ADD COLUMN responsavel VARCHAR DEFAULT 'suporte' NOT NULL"
                ))