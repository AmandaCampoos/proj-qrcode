"""Ponto de entrada da aplicação FastAPI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import Base, engine, migrate_sqlite_columns
from app.models.agendamento import AgendamentoSala
from app.models.chamado import Chamado
from app.models.sala import Sala
from app.routes import agendamentos, chamados, qrcodes, salas

Base.metadata.create_all(bind=engine)
migrate_sqlite_columns()

app = FastAPI(
    title="QR da Sala API",
    description="API para registro e gerenciamento de problemas e agendamentos de salas.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(salas.router)
app.include_router(chamados.router)
app.include_router(qrcodes.router)
app.include_router(agendamentos.router)


@app.get("/")
def home():
    """Endpoint de identificação da aplicação."""

    return {
        "message": "QR da Sala API funcionando!",
        "version": "0.2.0",
    }


@app.get("/health")
def health_check():
    """Endpoint destinado a health checks e monitoramento da aplicação."""

    return {"status": "healthy"}