"""Schemas utilizados para validar os dados das salas."""

from pydantic import BaseModel, ConfigDict


class SalaBase(BaseModel):
    """Campos básicos de uma sala."""

    nome: str
    bloco: str | None = None
    descricao: str | None = None
    qr_code: str
    tipo: str = "laboratorio"
    capacidade: int = 0
    status: str = "disponivel"


class SalaCreate(SalaBase):
    """Schema utilizado quando criamos uma sala."""

    pass


class SalaResponse(SalaBase):
    """Schema devolvido pela API."""

    id: int
    model_config = ConfigDict(from_attributes=True)