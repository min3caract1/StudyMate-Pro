# config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "studymate.db")

PUNTOS_ANALISIS = 5
PUNTOS_COMPLETAR_TECNICA = 10
PUNTOS_ESCRIBIR_DIARIO = 15
PUNTOS_CICLO_COMPLETADO = 3
BONO_RACHA = 5

EMOCIONES = ["feliz", "triste", "estresado", "enojado", "cansado", "ansioso"]

COLOR_FONDO = "#f7f9fc"
COLOR_PRIMARIO = "#2c3e50"
COLOR_SECUNDARIO = "#3498db"
COLOR_ACCENTO = "#e74c3c"
COLOR_EXITO = "#27ae60"
COLOR_ADVERTENCIA = "#f39c12"
COLOR_GRIS_CLARO = "#ecf0f1"
COLOR_TEXTO = "#2c3e50"