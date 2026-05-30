import unittest
import sqlite3
import tempfile
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from sentiment_analyzer import detectar_emocion, limpiar_texto
from recommender import recomendar_tecnica, obtener_config_temporizador, recomendar_recurso
import database as db
import gamification as gm
from utils import fecha_actual_str, fecha_simple, formatear_fecha

# ------------------------------------------------------------
# Pruebas del analizador de emociones
# ------------------------------------------------------------
class TestSentimentAnalyzer(unittest.TestCase):
    def test_limpiar_texto(self):
        self.assertEqual(limpiar_texto("Hola, ¿cómo estás?"), "hola cómo estás")
        self.assertEqual(limpiar_texto("  MAYÚSCULAS  "), "mayúsculas")
        self.assertEqual(limpiar_texto(""), "")

    def test_detectar_emocion_feliz(self):
        textos = ["Estoy muy feliz hoy", "Me siento alegre y motivado", "Qué bien, todo sale excelente"]
        for txt in textos:
            with self.subTest(txt=txt):
                self.assertEqual(detectar_emocion(txt), "feliz")

    def test_detectar_emocion_triste(self):
        textos = ["Me siento triste y cansado", "Estoy deprimido, sin ganas de nada", "Qué día tan abatido"]
        for txt in textos:
            with self.subTest(txt=txt):
                self.assertEqual(detectar_emocion(txt), "triste")

    def test_detectar_emocion_estresado(self):
        textos = ["Estoy estresado con los exámenes", "Tengo mucha presión"]
        # Nota: "Me siento ansioso y presionado" ahora es ansioso, no estresado
        for txt in textos:
            with self.subTest(txt=txt):
                self.assertEqual(detectar_emocion(txt), "estresado")

    def test_detectar_emocion_enojado(self):
        textos = ["Estoy enojado, todo me sale mal", "Me siento frustrado", "Estoy harto de esta situación"]
        for txt in textos:
            with self.subTest(txt=txt):
                self.assertEqual(detectar_emocion(txt), "enojado")

    def test_detectar_emocion_cansado(self):
        textos = ["Estoy cansado, necesito dormir", "Me siento fatigado", "Sin energía para estudiar"]
        for txt in textos:
            with self.subTest(txt=txt):
                self.assertEqual(detectar_emocion(txt), "cansado")

    def test_detectar_emocion_ansioso(self):
        textos = ["Estoy ansioso por los resultados", "Me siento inquieto", "Preocupado por el futuro", "Me siento ansioso y presionado"]
        for txt in textos:
            with self.subTest(txt=txt):
                self.assertEqual(detectar_emocion(txt), "ansioso")

# ------------------------------------------------------------
# Pruebas del recomendador
# ------------------------------------------------------------
class TestRecommender(unittest.TestCase):
    def test_recomendar_tecnica(self):
        tecnicas = {
            "feliz": "DEEP WORK",
            "triste": "MICRO-LOGROS",
            "estresado": "POMODORO",
            "enojado": "REENCUADRE",
            "cansado": "SIESTA",
            "ansioso": "CALMA"
        }
        for emocion, palabra_clave in tecnicas.items():
            with self.subTest(emocion=emocion):
                recomendacion = recomendar_tecnica(emocion)
                self.assertIsInstance(recomendacion, str)
                self.assertNotEqual(recomendacion, "")
                self.assertIn(palabra_clave.upper(), recomendacion.upper())

    def test_obtener_config_temporizador(self):
        configs = {
            "feliz": (50, 10, 4),
            "triste": (15, 5, 2),
            "estresado": (25, 5, 4),
            "enojado": (20, 5, 3),
            "cansado": (20, 5, 2),
            "ansioso": (15, 5, 3)
        }
        for emocion, esperado in configs.items():
            with self.subTest(emocion=emocion):
                self.assertEqual(obtener_config_temporizador(emocion), esperado)

    def test_recomendar_recurso(self):
        recurso = recomendar_recurso("feliz")
        self.assertIsInstance(recurso, str)
        self.assertNotEqual(recurso, "")

# ------------------------------------------------------------
# Pruebas de utilidades
# ------------------------------------------------------------
class TestUtils(unittest.TestCase):
    def test_fecha_actual_str(self):
        fecha = fecha_actual_str()
        self.assertRegex(fecha, r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}')

    def test_fecha_simple(self):
        fecha = fecha_simple()
        self.assertRegex(fecha, r'\d{4}-\d{2}-\d{2}')

    def test_formatear_fecha(self):
        self.assertEqual(formatear_fecha("2025-04-26 14:30:00"), "26/04/2025 14:30")
        self.assertEqual(formatear_fecha("fecha inválida"), "fecha inválida")

# ------------------------------------------------------------
# Pruebas de base de datos (usando archivo temporal)
# ------------------------------------------------------------
class TestDatabaseUnit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        cls.temp_db.close()
        cls.original_db_path = db.DB_PATH
        db.DB_PATH = cls.temp_db.name
        db.inicializar_bd()   # Crea las tablas en el archivo temporal

    @classmethod
    def tearDownClass(cls):
        db.DB_PATH = cls.original_db_path
        os.unlink(cls.temp_db.name)

    def setUp(self):
        conn = db.get_db_connection()
        cursor = conn.cursor()
        # Limpiar todas las tablas
        for tabla in ["sesiones", "diario", "tareas", "ciclos", "rachas", "config", "logros"]:
            cursor.execute(f"DELETE FROM {tabla}")
        # Restaurar valores iniciales de config
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('puntos_totales', '0')")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('nombre_usuario', 'Estudiante')")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('racha_actual', '0')")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('ciclos_totales', '0')")
        # Restaurar logros (asegurar que estén)
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (1, 'Primeros pasos', 'puntos >= 10', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (2, 'Constante', 'sesiones_completadas >= 5', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (3, 'Resiliente', 'emocion_triste_completada >= 3', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (4, 'Racha de oro', 'racha >= 7', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (5, 'Diario comprometido', 'entradas_diario >= 10', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (6, 'Ciclista maestro', 'ciclos_totales >= 20', 0)")
        conn.commit()
        conn.close()

    def test_registrar_sesion(self):
        puntos = db.registrar_sesion("feliz", "Deep Work", completada=False)
        self.assertEqual(puntos, db.PUNTOS_ANALISIS)
        self.assertEqual(db.obtener_puntos_totales(), db.PUNTOS_ANALISIS)
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT emocion, tecnica, completada FROM sesiones")
        row = cursor.fetchone()
        conn.close()
        self.assertEqual(row["emocion"], "feliz")
        self.assertEqual(row["tecnica"], "Deep Work")
        self.assertEqual(row["completada"], 0)

    def test_completar_sesion(self):
        db.registrar_sesion("triste", "Micro-logros", completada=False)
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
        total = db.obtener_puntos_totales()
        self.assertEqual(total, db.PUNTOS_ANALISIS + db.PUNTOS_COMPLETAR_TECNICA)

    def test_guardar_diario(self):
        exito = db.guardar_diario("Reflexión de prueba", "feliz", "Sí")
        self.assertTrue(exito)
        self.assertEqual(db.obtener_puntos_totales(), db.PUNTOS_ESCRIBIR_DIARIO)

    def test_agregar_y_eliminar_tarea(self):
        db.agregar_tarea("Tarea 1")
        db.agregar_tarea("Tarea 2")
        tareas = db.obtener_tareas(completadas=False)
        self.assertEqual(len(tareas), 2)
        id_tarea = tareas[0]["id"]
        db.actualizar_tarea(id_tarea, completada=True)
        self.assertEqual(len(db.obtener_tareas(completadas=False)), 1)
        self.assertEqual(len(db.obtener_tareas(completadas=True)), 1)
        db.eliminar_tareas_completadas()
        self.assertEqual(len(db.obtener_tareas(completadas=True)), 0)

    def test_registrar_ciclo(self):
        puntos = db.registrar_ciclo("estresado", 25, 5)
        self.assertEqual(puntos, db.PUNTOS_CICLO_COMPLETADO)
        self.assertEqual(db.obtener_ciclos_totales(), 1)

# ------------------------------------------------------------
# Pruebas de gamificación (usando archivo temporal)
# ------------------------------------------------------------
class TestGamificationUnit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        cls.temp_db.close()
        cls.original_db_path = db.DB_PATH
        db.DB_PATH = cls.temp_db.name
        db.inicializar_bd()

    @classmethod
    def tearDownClass(cls):
        db.DB_PATH = cls.original_db_path
        os.unlink(cls.temp_db.name)

    def setUp(self):
        conn = db.get_db_connection()
        cursor = conn.cursor()
        for tabla in ["sesiones", "diario", "tareas", "ciclos", "rachas", "config", "logros"]:
            cursor.execute(f"DELETE FROM {tabla}")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('puntos_totales', '0')")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('nombre_usuario', 'Estudiante')")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('racha_actual', '0')")
        cursor.execute("INSERT INTO config (clave, valor) VALUES ('ciclos_totales', '0')")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (1, 'Primeros pasos', 'puntos >= 10', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (2, 'Constante', 'sesiones_completadas >= 5', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (3, 'Resiliente', 'emocion_triste_completada >= 3', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (4, 'Racha de oro', 'racha >= 7', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (5, 'Diario comprometido', 'entradas_diario >= 10', 0)")
        cursor.execute("INSERT OR IGNORE INTO logros (id, nombre, condicion, desbloqueado) VALUES (6, 'Ciclista maestro', 'ciclos_totales >= 20', 0)")
        conn.commit()
        conn.close()

    def test_primeros_pasos(self):
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE config SET valor = '10' WHERE clave='puntos_totales'")
        conn.commit()
        conn.close()
        nuevos = gm.verificar_y_actualizar_logros()
        self.assertIn("Primeros pasos", nuevos)
        nuevos2 = gm.verificar_y_actualizar_logros()
        self.assertNotIn("Primeros pasos", nuevos2)

    def test_constante(self):
        for _ in range(5):
            db.registrar_sesion("feliz", "Deep Work", completada=True)
        nuevos = gm.verificar_y_actualizar_logros()
        self.assertIn("Constante", nuevos)

# ------------------------------------------------------------
# Ejecución
# ------------------------------------------------------------
if __name__ == "__main__":
    unittest.main(verbosity=2)