from .database import SessionLocal
from .models import Estado

def seed_estados():
    db = SessionLocal()

    estados = [
        ("Nuevo", 1, "#3498db"),
        ("Seguimiento", 2, "#f1c40f"),
        ("Vendido", 3, "#2ecc71"),
        ("Perdido", 4, "#e74c3c"),
    ]

    for nombre, orden, color in estados:
        existe = db.query(Estado).filter_by(nombre=nombre).first()
        if not existe:
            db.add(Estado(nombre=nombre, orden=orden, color=color))

    db.commit()
    db.close()