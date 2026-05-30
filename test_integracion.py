import unittest
import sqlite3
import tempfile
import os
import sys

# Añadimos el directorio actual al path
sys.path.insert(0, os.path.dirname(__file__))

from sentiment_analyzer import detectar_emocion
from recommender import recomendar_tecnica
import database as db
import gamification as gm
from utils import fecha_simple

class TestIntegracionStudyMate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Crear un archivo temporal para la base de datos de pruebas
        cls.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        cls.temp_db.close()
        # Guardar la ruta original y reemplazar
        cls.original_db_path = db.DB_PATH
        db.DB_PATH = cls.temp_db.name
        # Inicializar la base de datos (se crean las tablas)
        db.inicializar_bd()

    @classmethod
    def tearDownClass(cls):
        # Restaurar la ruta original y eliminar archivo temporal
        db.DB_PATH = cls.original_db_path
        os.unlink(cls.temp_db.name)

    def setUp(self):
        # Limpiar datos entre pruebas (opcional, se puede usar una transacción)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sesiones")
        cursor.execute("DELETE FROM diario")
        cursor.execute("DELETE FROM tareas")
        cursor.execute("DELETE FROM ciclos")
        cursor.execute("DELETE FROM rachas")
        cursor.execute("DELETE FROM config")
        cursor.execute("DELETE FROM logros")
        # Reiniciar valores por defecto en config
        cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('puntos_totales', '0')")
        cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('nombre_usuario', 'Estudiante')")
        cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('racha_actual', '0')")
        cursor.execute("INSERT OR IGNORE INTO config (clave, valor) VALUES ('ciclos_totales', '0')")
        # Insertar logros de nuevo
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (1, 'Primeros pasos', 'puntos >= 10', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (2, 'Constante', 'sesiones_completadas >= 5', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (3, 'Resiliente', 'emocion_triste_completada >= 3', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (4, 'Racha de oro', 'racha >= 7', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (5, 'Diario comprometido', 'entradas_diario >= 10', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (6, 'Ciclista maestro', 'ciclos_totales >= 20', 0)")
        conn.commit()
        conn.close()

    # ------------------------------------------------------------
    # Pruebas (los métodos son los mismos que tenías)
    # ------------------------------------------------------------
    def test_integracion_analisis_y_guardado(self):
        texto = "Estoy muy feliz y motivado para estudiar"
        emocion = detectar_emocion(texto)
        self.assertEqual(emocion, "feliz")
        tecnica = recomendar_tecnica(emocion)
        self.assertIn("Deep Work", tecnica)
        puntos = db.registrar_sesion(emocion, tecnica, completada=False)
        self.assertGreater(puntos, 0)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT emocion, tecnica, completada FROM sesiones ORDER BY id DESC LIMIT 1")
        fila = cursor.fetchone()
        conn.close()
        self.assertEqual(fila["emocion"], "feliz")
        self.assertEqual(fila["tecnica"], tecnica)
        self.assertEqual(fila["completada"], 0)

    def test_integracion_completar_tecnica(self):
        emocion = "triste"
        tecnica = recomendar_tecnica(emocion)
        db.registrar_sesion(emocion, tecnica, completada=False)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM sesiones ORDER BY id DESC LIMIT 1")
        sesion_id = cursor.fetchone()["id"]
        conn.close()
        # Completar
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE sesiones SET completada = 1, puntos_ganados = puntos_ganados + ? WHERE id = ?",
                       (db.PUNTOS_COMPLETAR_TECNICA, sesion_id))
        cursor.execute("UPDATE config SET valor = CAST(valor AS INTEGER) + ? WHERE clave='puntos_totales'",
                       (db.PUNTOS_COMPLETAR_TECNICA,))
        conn.commit()
        conn.close()
        db.actualizar_racha()
        puntos_totales = db.obtener_puntos_totales()
        self.assertGreaterEqual(puntos_totales, db.PUNTOS_ANALISIS + db.PUNTOS_COMPLETAR_TECNICA)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT completada FROM sesiones WHERE id = ?", (sesion_id,))
        completada = cursor.fetchone()["completada"]
        conn.close()
        self.assertEqual(completada, 1)

    def test_integracion_ciclo_temporizador(self):
        emocion = "estresado"
        estudio = 25
        descanso = 5
        puntos = db.registrar_ciclo(emocion, estudio, descanso)
        self.assertEqual(puntos, db.PUNTOS_CICLO_COMPLETADO)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT emocion, duracion_estudio, puntos_ganados FROM ciclos ORDER BY id DESC LIMIT 1")
        ciclo = cursor.fetchone()
        conn.close()
        self.assertEqual(ciclo["emocion"], emocion)
        self.assertEqual(ciclo["duracion_estudio"], estudio)
        self.assertEqual(ciclo["puntos_ganados"], db.PUNTOS_CICLO_COMPLETADO)
        ciclos_totales = db.obtener_ciclos_totales()
        self.assertEqual(ciclos_totales, 1)

    def test_integracion_diario(self):
        hoy = fecha_simple()
        reflexion = "Hoy estudié 2 horas, me sentí productivo"
        estado = "feliz"
        metas = "Sí"
        exito = db.guardar_diario(reflexion, estado, metas)
        self.assertTrue(exito)
        puntos = db.obtener_puntos_totales()
        self.assertEqual(puntos, db.PUNTOS_ESCRIBIR_DIARIO)
        exito2 = db.guardar_diario("Otra reflexión", "triste", "No")
        self.assertTrue(exito2)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as total FROM diario WHERE fecha = ?", (hoy,))
        total = cursor.fetchone()["total"]
        conn.close()
        self.assertEqual(total, 1)

    def test_integracion_tareas(self):
        db.agregar_tarea("Revisar apuntes de matemáticas")
        db.agregar_tarea("Hacer ejercicio")
        tareas = db.obtener_tareas(completadas=False)
        self.assertEqual(len(tareas), 2)
        id_tarea = tareas[0]["id"]
        db.actualizar_tarea(id_tarea, completada=True)
        pendientes = db.obtener_tareas(completadas=False)
        self.assertEqual(len(pendientes), 1)
        completadas = db.obtener_tareas(completadas=True)
        self.assertEqual(len(completadas), 1)
        db.eliminar_tareas_completadas()
        self.assertEqual(len(db.obtener_tareas(completadas=True)), 0)

    def test_integracion_logros(self):
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE config SET valor = '15' WHERE clave='puntos_totales'")
        conn.commit()
        conn.close()
        nuevos = gm.verificar_y_actualizar_logros()
        self.assertIn("Primeros pasos", nuevos)
        for i in range(5):
            db.registrar_sesion("feliz", "Deep Work", completada=True)
        nuevos2 = gm.verificar_y_actualizar_logros()
        self.assertIn("Constante", nuevos2)

if __name__ == "__main__":
    unittest.main(verbosity=2)