# gamification.py
import database as db

def verificar_y_actualizar_logros():
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, condicion FROM logros WHERE desbloqueado=0")
    pendientes = cursor.fetchall()
    
    puntos_totales = db.obtener_puntos_totales()
    cursor.execute("SELECT COUNT(*) as total FROM sesiones WHERE completada=1")
    sesiones_completadas = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM sesiones WHERE emocion='triste' AND completada=1")
    tristes_completadas = cursor.fetchone()['total']
    racha = db.obtener_racha()
    cursor.execute("SELECT COUNT(*) as total FROM diario")
    entradas_diario = cursor.fetchone()['total']
    ciclos_totales = db.obtener_ciclos_totales()
    
    nuevos = []
    for logro in pendientes:
        cond = logro['condicion']
        cumple = False
        if cond == 'puntos >= 10':
            cumple = (puntos_totales >= 10)
        elif cond == 'sesiones_completadas >= 5':
            cumple = (sesiones_completadas >= 5)
        elif cond == 'emocion_triste_completada >= 3':
            cumple = (tristes_completadas >= 3)
        elif cond == 'racha >= 7':
            cumple = (racha >= 7)
        elif cond == 'entradas_diario >= 10':
            cumple = (entradas_diario >= 10)
        elif cond == 'ciclos_totales >= 20':
            cumple = (ciclos_totales >= 20)
        if cumple:
            cursor.execute("UPDATE logros SET desbloqueado=1 WHERE id=?", (logro['id'],))
            nuevos.append(logro['nombre'])
    conn.commit()
    conn.close()
    return nuevos

def obtener_logros_desbloqueados():
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM logros WHERE desbloqueado=1")
    rows = cursor.fetchall()
    conn.close()
    return [row['nombre'] for row in rows]