# verificar.py
from app import create_app, db
from models import User

app = create_app()
with app.app_context():
    columnas = [c.name for c in User.__table__.columns]
    print("✅ Columnas en User:")
    for col in columnas:
        print(f"  - {col}")