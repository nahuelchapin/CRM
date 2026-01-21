from sqlalchemy import Column, Integer, String, Date, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import date

from .database import Base


# =========================
# USUARIO (por ahora 1 solo)
# =========================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)


# =========================
# ESTADOS / PIPELINE
# =========================
class Estado(Base):
    __tablename__ = "estados"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True)
    orden = Column(Integer)
    color = Column(String)              # ej: "azul", "verde", "rojo"
    es_final = Column(Boolean, default=False)

    leads = relationship("Lead", back_populates="estado")


# =========================
# LEADS
# =========================
class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)

    nombre = Column(String)
    telefono = Column(String)
    email = Column(String)

    origen = Column(String)             # WhatsApp, Instagram, Referido, etc
    etiqueta = Column(String)           # caliente / tibio / frío

    estado_id = Column(Integer, ForeignKey("estados.id"))

    fecha_creacion = Column(Date, default=date.today)
    fecha_actualizacion = Column(Date, default=date.today)

    recordatorio_fecha = Column(Date, nullable=True)
    recordatorio_prioridad = Column(String, nullable=True)  # alta / media / baja
    recordatorio_completado = Column(Boolean, default=False)

    vendido = Column(Boolean, default=False)

    estado = relationship("Estado", back_populates="leads")
    historial = relationship("HistorialLead", back_populates="lead")

    presupuesto_texto = Column(String, nullable=True)


# =========================
# HISTORIAL DE CAMBIOS
# =========================
class HistorialLead(Base):
    __tablename__ = "historial_leads"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))

    accion = Column(String)          # ej: "Cambio de estado"
    descripcion = Column(String)     # texto humano
    fecha = Column(Date, default=date.today)

    lead = relationship("Lead", back_populates="historial")