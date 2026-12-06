"""Endpoints relacionados ao ciclo de vida dos chamados."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.chamado import Chamado

router = APIRouter(prefix="/chamados", tags=["Chamados"])


def determinar_responsavel(categoria: str) -> str:
    categoria_normalizada = categoria.lower().strip()

    if categoria_normalizada in {"limpeza", "limpo", "faxina", "sujeira", "poeira"}:
        return "limpeza"

    if categoria_normalizada in {"ti", "informatica", "internet", "rede", "projetor", "software", "hardware"}:
        return "ti"

    if categoria_normalizada in {"manutencao", "reparo", "estrutura", "cadeira", "porta"}:
        return "manutencao"

    return "suporte"


@router.post("/")
def criar_chamado(chamado_data: dict, db: Session = Depends(get_db)):
    """Registra uma nova ocorrência associada a uma sala."""

    categoria = str(chamado_data.get("categoria", "")).strip()
    if not categoria:
        raise HTTPException(status_code=400, detail="Categoria é obrigatória.")

    chamado = Chamado(
        sala_id=chamado_data["sala_id"],
        categoria=categoria,
        responsavel=determinar_responsavel(categoria),
        descricao=chamado_data.get("descricao"),
        status="aberto",
    )

    db.add(chamado)
    db.commit()
    db.refresh(chamado)

    return chamado


@router.get("/")
def listar_chamados(db: Session = Depends(get_db)):
    """Retorna os chamados registrados em ordem decrescente."""

    return db.query(Chamado).order_by(Chamado.id.desc()).all()


@router.get("/{chamado_id}")
def obter_chamado(chamado_id: int, db: Session = Depends(get_db)):
    """Retorna os dados de um chamado específico."""

    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()

    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado.")

    return chamado


@router.patch("/{chamado_id}/status")
def atualizar_status(chamado_id: int, status_data: dict, db: Session = Depends(get_db)):
    """Atualiza o estado operacional de um chamado."""

    chamado = db.query(Chamado).filter(Chamado.id == chamado_id).first()

    if not chamado:
        raise HTTPException(status_code=404, detail="Chamado não encontrado.")

    novo_status = status_data.get("status")
    status_validos = {"aberto", "em_atendimento", "resolvido"}

    if novo_status not in status_validos:
        raise HTTPException(status_code=400, detail="Status inválido.")

    chamado.status = novo_status
    db.commit()
    db.refresh(chamado)

    return chamado