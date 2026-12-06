"""Rotas relacionadas às salas."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.agendamento import AgendamentoSala
from app.models.sala import Sala
from app.schemas.sala import SalaCreate, SalaResponse

router = APIRouter(prefix="/salas", tags=["Salas"])


@router.post("/", response_model=SalaResponse)
def criar_sala(sala: SalaCreate, db: Session = Depends(get_db)):
    """Cria uma nova sala no sistema."""

    sala_existente = db.query(Sala).filter(Sala.qr_code == sala.qr_code).first()
    if sala_existente:
        raise HTTPException(status_code=400, detail="Já existe uma sala com esse QR Code.")

    nova_sala = Sala(
        nome=sala.nome,
        bloco=sala.bloco,
        descricao=sala.descricao,
        qr_code=sala.qr_code,
        tipo=sala.tipo,
        capacidade=sala.capacidade,
        status=sala.status,
    )

    db.add(nova_sala)
    db.commit()
    db.refresh(nova_sala)

    return nova_sala


@router.get("/", response_model=list[SalaResponse])
def listar_salas(db: Session = Depends(get_db)):
    """Retorna todas as salas cadastradas."""

    return db.query(Sala).all()


@router.get("/{sala_id}", response_model=SalaResponse)
def buscar_sala(sala_id: int, db: Session = Depends(get_db)):
    """Busca uma sala pelo ID."""

    sala = db.query(Sala).filter(Sala.id == sala_id).first()

    if not sala:
        raise HTTPException(status_code=404, detail="Sala não encontrada.")

    return sala


@router.get("/{sala_id}/disponibilidade")
def verificar_disponibilidade(
    sala_id: int,
    inicio: datetime = Query(...),
    fim: datetime = Query(...),
    db: Session = Depends(get_db),
):
    """Verifica se a sala está livre em um intervalo informado."""

    sala = db.query(Sala).filter(Sala.id == sala_id).first()
    if not sala:
        raise HTTPException(status_code=404, detail="Sala não encontrada.")

    if fim <= inicio:
        raise HTTPException(status_code=400, detail="O horário final deve ser maior que o inicial.")

    conflito = (
        db.query(AgendamentoSala)
        .filter(AgendamentoSala.sala_id == sala_id)
        .filter(AgendamentoSala.status != "cancelado")
        .filter(AgendamentoSala.inicio < fim)
        .filter(AgendamentoSala.fim > inicio)
        .first()
    )

    disponivel = conflito is None

    return {
        "sala_id": sala_id,
        "nome": sala.nome,
        "inicio": inicio,
        "fim": fim,
        "disponivel": disponivel,
        "status": "disponivel" if disponivel else "ocupada",
    }