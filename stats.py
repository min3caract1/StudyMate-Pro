# stats.py
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import database as db
from collections import Counter

def mostrar_grafico_emociones():
    # Cambia el límite de 50 a None (todas) o a un número grande como 10000
    sesiones = db.obtener_sesiones_recientes(limite=10000)  # O usa None
    if not sesiones:
        plt.figure()
        plt.text(0.5, 0.5, "No hay datos suficientes.\nRealiza algunas sesiones de estudio.", ha='center', va='center')
        plt.axis('off')
        plt.show()
        return
    emociones = [s['emocion'] for s in sesiones]
    conteo = Counter(emociones)
    etiquetas = list(conteo.keys())
    valores = list(conteo.values())
    plt.figure(figsize=(7,5))
    plt.bar(etiquetas, valores, color=['#2ecc71','#3498db','#e67e22','#e74c3c','#f1c40f','#9b59b6'])
    plt.title("Frecuencia de emociones en tus estudios")
    plt.xlabel("Emoción")
    plt.ylabel("Número de veces")
    plt.tight_layout()
    plt.show()

def mostrar_evolucion_puntos():
    sesiones = db.obtener_sesiones_recientes(limite=10000)  # Igual cambiar límite
    if not sesiones:
        return
    fechas = [s['fecha'][:10] for s in sesiones[::-1]]
    puntos_acum = []
    total = 0
    for s in sesiones[::-1]:
        total += s['puntos_ganados']
        puntos_acum.append(total)
    plt.figure(figsize=(8,4))
    plt.plot(fechas, puntos_acum, marker='o', color='green')
    plt.title("Evolución de puntos totales")
    plt.xlabel("Fecha")
    plt.ylabel("Puntos acumulados")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()