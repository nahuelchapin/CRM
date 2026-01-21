from sqlalchemy.orm import Session
from . import models, schemas


def create_lead(db: Session, lead: schemas.LeadCreate):
    db_lead = models.Lead(**lead.dict())
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    return db_lead


def get_leads(db: Session):
    return db.query(models.Lead).order_by(models.Lead.creado_en.desc()).all()


def get_lead(db: Session, lead_id: int):
    return db.query(models.Lead).filter(models.Lead.id == lead_id).first()


def update_lead(db: Session, lead_id: int, lead: schemas.LeadUpdate):
    db_lead = get_lead(db, lead_id)
    if not db_lead:
        return None

    for key, value in lead.dict(exclude_unset=True).items():
        setattr(db_lead, key, value)

    db.commit()
    db.refresh(db_lead)
    return db_lead

def get_estados(db: Session):
    return db.query(models.Estado).order_by(models.Estado.orden).all()


def move_lead_estado(db: Session, lead_id: int, estado_id: int):
    lead = get_lead(db, lead_id)
    if not lead:
        return None

    lead.estado_id = estado_id
    db.commit()
    db.refresh(lead)
    return lead

def create_recordatorio(db: Session, recordatorio: schemas.RecordatorioCreate):
    db_rec = models.Recordatorio(**recordatorio.dict())
    db.add(db_rec)
    db.commit()
    db.refresh(db_rec)
    return db_rec


def get_recordatorios_pendientes(db: Session):
    return db.query(models.Recordatorio)\
        .filter(models.Recordatorio.completado == 0)\
        .order_by(models.Recordatorio.fecha).all()


def completar_recordatorio(db: Session, recordatorio_id: int):
    rec = db.query(models.Recordatorio)\
        .filter(models.Recordatorio.id == recordatorio_id)\
        .first()
    if not rec:
        return None

    rec.completado = 1
    db.commit()
    db.refresh(rec)
    return rec