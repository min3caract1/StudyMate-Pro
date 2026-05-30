# database.py
import sqlite3
import os
from config import DB_PATH, PUNTOS_ANALISIS, PUNTOS_COMPLETAR_TECNICA, PUNTOS_ESCRIBIR_DIARIO, PUNTOS_CICLO_COMPLETADO, BONO_RACHA
from utils import fecha_simple, fecha_actual_str

def get_db_connection():
    # Si es base de datos en memoria, conectar directamente sin crear directorios
    if DB_PATH == ":memory:":
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        return conn
    # Caso normal: crear directorio y conectar
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_bd():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sesiones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            emocion TEXT NOT NULL,
            tecnica TEXT NOT NULL,
            completada INTEGER DEFAULT 0,
            puntos_ganados INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT UNIQUE NOT NULL,
            reflexion TEXT,
            estado_animo TEXT,
            cumpli_metas TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS config (
            clave TEXT PRIMARY KEY,
            valor TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rachas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT UNIQUE NOT NULL,
            activo INTEGER DEFAULT 1
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            condicion TEXT NOT NULL,
            desbloqueado INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ciclos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            emocion TEXT NOT NULL,
            duracion_estudio INTEGER,
            duracion_descanso INTEGER,
            completado INTEGER DEFAULT 1,
            puntos_ganados INTEGER DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descripcion TEXT NOT NULL,
            completada INTEGER DEFAULT 0,
            fecha_creacion TEXT NOT NULL
        )
    ''')

    # Insertar valores por defecto en config
    cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('puntos_totales', '0')")
    cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('nombre_usuario', 'Estudiante')")
    cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('racha_actual', '0')")
    cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('ciclos_totales', '0')")

    # Insertar logros
    cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (1, 'Primeros pasos', 'puntos >= 10', 0)")
    cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (2, 'Constante', 'sesiones_completadas >= 5', 0)")
    cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (3, 'Resiliente', 'emocion_triste_completada >= 3', 0)")
    cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (4, 'Racha de oro', 'racha >= 7', 0)")
    cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (5, 'Diario comprometido', 'entradas_diario >= 10', 0)")
    cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (6, 'Ciclista maestro', 'ciclos_totales >= 20', 0)")

    conn.commit()
    conn.close()

# Inicializar BD en modo normal (archivo). Para pruebas en memoria se hará explícitamente.
if DB_PATH != ":memory:":
    inicializar_bd()

# ------------------------------------------------------------
# Funciones de negocio (registrar_sesion, etc.)
# ------------------------------------------------------------
def registrar_sesion(emocion, tecnica, completada=False, puntos_extra=0):
    conn = get_db_connection()
    cursor = conn.cursor()
    fecha = fecha_actual_str()
    puntos = PUNTOS_ANALISIS + puntos_extra
    if completada:
        puntos += PUNTOS_COMPLETAR_TECNICA

    cursor.execute('''
        INSERT INTO sesiones (fecha, emocion, tecnica, completada, puntos_ganados)
        VALUES (?, ?, ?, ?, ?)
    ''', (fecha, emocion, tecnica, int(completada), puntos))

    cursor.execute("SELECT valor FROM config WHERE clave='puntos_totales'")
    total = int(cursor.fetchone()['valor'])
    cursor.execute("UPDATE config SET valor = ? WHERE clave='puntos_totales'", (str(total + puntos),))

    conn.commit()
    conn.close()
    return puntos

def obtener_puntos_totales():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM config WHERE clave='puntos_totales'")
    puntos = int(cursor.fetchone()['valor'])
    conn.close()
    return puntos

def obtener_sesiones_recientes(limite=50):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT fecha, emocion, tecnica, completada, puntos_ganados
        FROM sesiones
        ORDER BY fecha DESC
        LIMIT ?
    ''', (limite,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def guardar_diario(reflexion, estado_animo, cumpli_metas):
    hoy = fecha_simple()
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO diario (fecha, reflexion, estado_animo, cumpli_metas)
            VALUES (?, ?, ?, ?)
        ''', (hoy, reflexion, estado_animo, cumpli_metas))
        conn.commit()
        cursor.execute("SELECT valor FROM config WHERE clave='puntos_totales'")
        puntos_actuales = int(cursor.fetchone()['valor'])
        cursor.execute("UPDATE config SET valor = ? WHERE clave='puntos_totales'", (str(puntos_actuales + PUNTOS_ESCRIBIR_DIARIO),))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error guardando diario:", e)
        conn.close()
        return False

def obtener_diario(limite=10):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT fecha, reflexion, estado_animo, cumpli_metas
        FROM diario
        ORDER BY fecha DESC
        LIMIT ?
    ''', (limite,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def actualizar_racha():
    hoy = fecha_simple()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT activo FROM rachas WHERE fecha = ?", (hoy,))
    existe = cursor.fetchone()
    if not existe:
        from datetime import datetime, timedelta
        ayer = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        cursor.execute("SELECT activo FROM rachas WHERE fecha = ?", (ayer,))
        racha_ayer = cursor.fetchone()
        if racha_ayer and racha_ayer['activo'] == 1:
            cursor.execute("INSERT INTO rachas (fecha, activo) VALUES (?, 1)", (hoy,))
            cursor.execute("SELECT valor FROM config WHERE clave='racha_actual'")
            racha_actual = int(cursor.fetchone()['valor'])
            nueva_racha = racha_actual + 1
        else:
            cursor.execute("INSERT INTO rachas (fecha, activo) VALUES (?, 1)", (hoy,))
            nueva_racha = 1
        cursor.execute("UPDATE config SET valor = ? WHERE clave='racha_actual'", (str(nueva_racha),))
        if nueva_racha % 3 == 0:
            cursor.execute("SELECT valor FROM config WHERE clave='puntos_totales'")
            puntos = int(cursor.fetchone()['valor'])
            cursor.execute("UPDATE config SET valor = ? WHERE clave='puntos_totales'", (str(puntos + BONO_RACHA),))
    conn.commit()
    conn.close()

def obtener_racha():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM config WHERE clave='racha_actual'")
    racha = int(cursor.fetchone()['valor'])
    conn.close()
    return racha

def registrar_ciclo(emocion, duracion_estudio, duracion_descanso):
    conn = get_db_connection()
    cursor = conn.cursor()
    fecha = fecha_actual_str()
    puntos = PUNTOS_CICLO_COMPLETADO
    cursor.execute('''
        INSERT INTO ciclos (fecha, emocion, duracion_estudio, duracion_descanso, completado, puntos_ganados)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (fecha, emocion, duracion_estudio, duracion_descanso, 1, puntos))

    cursor.execute("SELECT valor FROM config WHERE clave='puntos_totales'")
    total = int(cursor.fetchone()['valor'])
    cursor.execute("UPDATE config SET valor = ? WHERE clave='puntos_totales'", (str(total + puntos),))

    cursor.execute("SELECT valor FROM config WHERE clave='ciclos_totales'")
    row = cursor.fetchone()
    ciclos = int(row['valor']) if row else 0
    cursor.execute("UPDATE config SET valor = ? WHERE clave='ciclos_totales'", (str(ciclos + 1),))

    conn.commit()
    conn.close()
    return puntos

def obtener_ciclos_totales():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM config WHERE clave='ciclos_totales'")
    row = cursor.fetchone()
    ciclos = int(row['valor']) if row else 0
    conn.close()
    return ciclos

def agregar_tarea(descripcion):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO tareas (descripcion, completada, fecha_creacion)
        VALUES (?, ?, ?)
    ''', (descripcion, 0, fecha_actual_str()))
    conn.commit()
    conn.close()

def obtener_tareas(completadas=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if completadas is None:
        cursor.execute("SELECT id, descripcion, completada, fecha_creacion FROM tareas ORDER BY completada ASC, fecha_creacion DESC")
    else:
        cursor.execute("SELECT id, descripcion, completada, fecha_creacion FROM tareas WHERE completada = ? ORDER BY fecha_creacion DESC", (1 if completadas else 0,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def actualizar_tarea(id_tarea, completada=None, descripcion=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if completada is not None:
        cursor.execute("UPDATE tareas SET completada = ? WHERE id = ?", (int(completada), id_tarea))
    if descripcion is not None:
        cursor.execute("UPDATE tareas SET descripcion = ? WHERE id = ?", (descripcion, id_tarea))
    conn.commit()
    conn.close()

def eliminar_tarea(id_tarea):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tareas WHERE id = ?", (id_tarea,))
    conn.commit()
    conn.close()

def eliminar_tareas_completadas():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tareas WHERE completada = 1")
    conn.commit()
    conn.close()