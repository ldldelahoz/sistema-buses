# migrar_panico.py
import sqlite3
import os

db_path = 'instance/buses.db'
if not os.path.exists(db_path):
    db_path = 'buses.db'

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS alertas_panico (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conductor_id INTEGER NOT NULL,
        bus_id INTEGER NOT NULL,
        latitud REAL NOT NULL,
        longitud REAL NOT NULL,
        fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
        atendida BOOLEAN DEFAULT 0,
        atendida_por INTEGER,
        fecha_atencion DATETIME,
        notas TEXT
    )
''')
conn.commit()
conn.close()
print("Tabla 'alertas_panico' creada/verificada")