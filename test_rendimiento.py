import time
from sentiment_analyzer import detectar_emocion

textos = [
    "Estoy muy feliz",
    "Me siento triste",
    "Estoy estresado",
    "Estoy enojado",
    "Estoy cansado",
    "Estoy ansioso"
] * 10  # 60 textos en total

inicio = time.time()
for t in textos:
    detectar_emocion(t)
fin = time.time()

promedio = (fin - inicio) / len(textos)
print(f"Tiempo promedio por análisis: {promedio:.4f} segundos")