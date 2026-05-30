# test_carga.py - Insertar sesiones en la BD real de StudyMate
import sys
import os

# Asegurar que la importación de los módulos use la misma ruta que la app
sys.path.insert(0, os.path.dirname(__file__))

import database as db
from utils import fecha_actual_str

def insertar_sesiones(cantidad=10000):
    print(f"Conectando a la base de datos: {db.DB_PATH}")
    
    # Crear respaldo si la BD ya existe
    if os.path.exists(db.DB_PATH):
        import shutil
        backup = db.DB_PATH + ".backup"
        shutil.copy(db.DB_PATH, backup)
        print(f"Backup creado en {backup}")
    
    print(f"Insertando {cantidad} sesiones...")
    for i in range(cantidad):
        db.registrar_sesion("feliz", "Deep Work", completada=False)
        if (i + 1) % 100 == 0:
            print(f"Progreso: {i+1}/{cantidad} sesiones insertadas.")
    
    # Verificar
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sesiones")
    total = cursor.fetchone()[0]
    conn.close()
    print(f"\n✅ Total de sesiones en la BD: {total}")

if __name__ == "__main__":
    # Cambia el número aquí para prueba de carga (1000) o estrés (10000)
    insertar_sesiones(10000)