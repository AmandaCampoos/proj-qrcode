"""Modelo da tabela de salas."""

from sqlalchemy import Column, Integer, String

from app.database.connection import Base


class Sala(Base):
    """Representa uma sala cadastrada no sistema."""

    __tablename__ = "salas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    bloco = Column(String, nullable=True)
    descricao = Column(String, nullable=True)
    qr_code = Column(String, unique=True, nullable=False, index=True)
    tipo = Column(String, nullable=False, default="laboratorio")
    capacidade = Column(Integer, nullable=False, default=0)
    status = Column(String, nullable=False, default="disponivel")