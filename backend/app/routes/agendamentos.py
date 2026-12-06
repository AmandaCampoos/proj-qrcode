from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.agendamento import AgendamentoSala
from app.models.sala import Sala
from app.schemas.agendamento import AgendamentoCreate, AgendamentoResponse

router = APIRouter(prefix="/agendamentos", tags=["Agendamentos"])


@router.post("/", response_model=AgendamentoResponse)
def criar_agendamento(agendamento: AgendamentoCreate, db: Session = Depends(get_db)):
    sala = db.query(Sala).filter(Sala.id == agendamento.sala_id).first()
    if not sala:
        raise HTTPException(status_code=404, detail="Sala não encontrada.")

    if agendamento.fim <= agendamento.inicio:
        raise HTTPException(status_code=400, detail="O horário final deve ser maior que o inicial.")

    conflito = (
        db.query(AgendamentoSala)
        .filter(AgendamentoSala.sala_id == agendamento.sala_id)
        .filter(AgendamentoSala.status != "cancelado")
        .filter(AgendamentoSala.inicio < agendamento.fim)
        .filter(AgendamentoSala.fim > agendamento.inicio)
        .first()
    )

    if conflito:
        raise HTTPException(status_code=409, detail="A sala já está agendada para esse intervalo.")

    novo_agendamento = AgendamentoSala(
        sala_id=agendamento.sala_id,
        titulo=agendamento.titulo,
        descricao=agendamento.descricao,
        inicio=agendamento.inicio,
        fim=agendamento.fim,
        status="confirmado",
    )

    db.add(novo_agendamento)
    db.commit()
    db.refresh(novo_agendamento)
    return novo_agendamento


@router.get("/", response_model=list[AgendamentoResponse])
def listar_agendamentos(db: Session = Depends(get_db)):
    return db.query(AgendamentoSala).order_by(AgendamentoSala.inicio.asc()).all()


@router.get("/sala/{sala_id}", response_model=list[AgendamentoResponse])
def listar_agendamentos_por_sala(sala_id: int, db: Session = Depends(get_db)):
    return (
        db.query(AgendamentoSala)
        .filter(AgendamentoSala.sala_id == sala_id)
        .order_by(AgendamentoSala.inicio.asc())
        .all()
    )
