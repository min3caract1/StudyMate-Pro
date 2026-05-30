# utils.py
from datetime import datetime

def fecha_actual_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def fecha_simple():
    return datetime.now().strftime("%Y-%m-%d")

def formatear_fecha(fecha_str):
    try:
        dt = datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return fecha_str