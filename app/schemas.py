from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LeadBase(BaseModel):
    nombre: str
    apellido: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    origen: Optional[str] = None
    estado_id: Optional[int] = None
    presupuesto: Optional[str] = None
    notas: Optional[str] = None
    etiquetas: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(LeadBase):
    pass


class LeadResponse(LeadBase):
    id: int
    creado_en: datetime

    class Config:
        orm_mode = True

class EstadoResponse(BaseModel):
    id: int
    nombre: str
    orden: int
    color: str

    class Config:
        orm_mode = True

class RecordatorioCreate(BaseModel):
    lead_id: int
    titulo: str
    fecha: datetime
    prioridad: str = "Media"


class RecordatorioResponse(RecordatorioCreate):
    id: int
    completado: int
    creado_en: datetime

    class Config:
        orm_mode = True