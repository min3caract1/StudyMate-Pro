# quotes.py
import random

frases = {
    "feliz": [
        "🌟 La felicidad te da alas para volar en el estudio. ¡Aprovecha cada momento!",
        "🎯 Cuando estás feliz, tu cerebro aprende más rápido. Sigue así.",
        "📚 Disfruta el proceso; el conocimiento es un tesoro que nadie te quitará."
    ],
    "triste": [
        "💪 Está bien sentirse triste. Pero recuerda: cada pequeño paso cuenta.",
        "🌱 Hasta los días grises ayudan a crecer. No te rindas.",
        "📖 Estudiar puede ser un refugio. Concéntrate en una tarea pequeña."
    ],
    "estresado": [
        "🧘 Respira. Una cosa a la vez. El estrés es manejable.",
        "⏳ No necesitas abarcar todo. Divide y vencerás.",
        "🎵 Tómate 5 minutos para escuchar tu canción favorita, luego continúa."
    ],
    "enojado": [
        "✍️ Escribe tu enojo, luego rómpelo. Libera esa energía.",
        "🌬️ Respira profundo. El enojo nubla, la calma educa.",
        "🛑 Haz una pausa de 10 minutos antes de estudiar."
    ],
    "cansado": [
        "😴 Una siesta de 20 minutos puede ser más efectiva que 2 horas de estudio forzado.",
        "💧 Hidrátate. El cansancio a veces es solo deshidratación.",
        "🏃 Levántate, estírate y vuelve con más energía."
    ],
    "ansioso": [
        "📝 Haz una lista de tareas. Verás que no son tantas.",
        "🎧 Prueba sonidos de naturaleza para calmar la ansiedad.",
        "🌿 Concéntrate en tu respiración 2 minutos antes de estudiar."
    ]
}

def obtener_frase(emocion):
    lista = frases.get(emocion, frases["estresado"])
    return random.choice(lista)