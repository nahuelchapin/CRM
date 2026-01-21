from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import date
from jose import JWTError, jwt

from .database import SessionLocal, engine
from .models import Base, User, Lead, Estado
from .auth import (
    hash_password,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)

# --------------------------------------------------
# APP + DB
# --------------------------------------------------

app = FastAPI(title="CRM Nahuel 1.0")
Base.metadata.create_all(bind=engine)

# --------------------------------------------------
# OAUTH
# --------------------------------------------------

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# --------------------------------------------------
# DB DEPENDENCY
# --------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --------------------------------------------------
# AUTH HELPERS
# --------------------------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401)
    except JWTError:
        raise HTTPException(status_code=401)

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=401)

    return user

# --------------------------------------------------
# ROOT
# --------------------------------------------------

@app.get("/")
def home():
    return {"status": "CRM funcionando"}

# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")

    token = create_access_token({"sub": user.email})

    return {
        "access_token": token,
        "token_type": "bearer"
    }

# --------------------------------------------------
# CREAR USUARIO (1 sola vez)
# --------------------------------------------------

@app.post("/crear-usuario")
def crear_usuario(
    email: str,
    password: str,
    db: Session = Depends(get_db)
):
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Usuario ya existe")

    user = User(
        email=email,
        password=hash_password(password)
    )
    db.add(user)
    db.commit()

    return {"status": "usuario creado"}

# --------------------------------------------------
# LEADS
# --------------------------------------------------

@app.post("/leads")
def crear_lead(
    nombre: str,
    telefono: str,
    email: str | None = None,
    origen: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lead = Lead(
        nombre=nombre,
        telefono=telefono,
        email=email,
        origen=origen,
        fecha_creacion=date.today()
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)

    return lead

@app.get("/leads")
def listar_leads(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Lead).all()

# --------------------------------------------------
# ESTADOS / PIPELINE
# --------------------------------------------------

@app.post("/estados")
def crear_estado(
    nombre: str,
    orden: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    estado = Estado(nombre=nombre, orden=orden)
    db.add(estado)
    db.commit()
    return estado

@app.get("/pipeline")
def ver_pipeline(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    estados = db.query(Estado).order_by(Estado.orden).all()
    resultado = []

    for estado in estados:
        leads = db.query(Lead).filter(Lead.estado_id == estado.id).all()
        resultado.append({
            "estado": estado.nombre,
            "leads": leads
        })

    return resultado

# --------------------------------------------------
# RECORDATORIOS
# --------------------------------------------------

@app.post("/leads/{lead_id}/recordatorio")
def agregar_recordatorio(
    lead_id: int,
    fecha: date,
    prioridad: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead no encontrado")

    lead.recordatorio_fecha = fecha
    lead.recordatorio_prioridad = prioridad
    lead.recordatorio_completado = False
    db.commit()

    return {"status": "recordatorio agregado"}

@app.post("/recordatorios/{lead_id}/completar")
def completar_recordatorio(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404)

    lead.recordatorio_completado = True
    lead.fecha_actualizacion = date.today()
    db.commit()

    return {"status": "recordatorio completado"}

# --------------------------------------------------
# DASHBOARD LLAMADAS
# --------------------------------------------------

@app.get("/dashboard/llamadas")
def dashboard_llamadas(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    hoy = date.today()
    leads = db.query(Lead).filter(
        Lead.recordatorio_fecha != None,
        Lead.recordatorio_completado == False
    ).order_by(
        Lead.recordatorio_fecha,
        Lead.recordatorio_prioridad.desc()
    ).all()

    resultado = []

    for lead in leads:
        if lead.recordatorio_fecha < hoy:
            alerta = "rojo"
        elif lead.recordatorio_fecha == hoy:
            alerta = "amarillo"
        else:
            alerta = "verde"

        resultado.append({
            "id": lead.id,
            "nombre": lead.nombre,
            "telefono": lead.telefono,
            "fecha": str(lead.recordatorio_fecha),
            "prioridad": lead.recordatorio_prioridad,
            "alerta": alerta
        })

    return resultado