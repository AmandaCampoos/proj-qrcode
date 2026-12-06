from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AgendamentoCreate(BaseModel):
    sala_id: int
    titulo: str
    descricao: str | None = None
    inicio: datetime
    fim: datetime


class AgendamentoResponse(BaseModel):
    id: int
    sala_id: int
    titulo: str
    descricao: str | None = None
    inicio: datetime
    fim: datetime
    status: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
