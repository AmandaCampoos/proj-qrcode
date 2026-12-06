"""Modelo dos chamados registrados pelos usuários."""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String

from app.database.connection import Base


class Chamado(Base):
    """Representa um problema informado por um usuário."""

    __tablename__ = "chamados"

    id = Column(Integer, primary_key=True, index=True)
    sala_id = Column(Integer, ForeignKey("salas.id"), nullable=False)
    categoria = Column(String, nullable=False)
    responsavel = Column(String, nullable=False, default="suporte")
    descricao = Column(String, nullable=True)
    status = Column(String, default="aberto", nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )