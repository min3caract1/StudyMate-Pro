# recommender.py
from config import EMOCIONES

def recomendar_tecnica(emocion):
    tecnicas = {
        "feliz": "🎉 **TÉCNICA: ESTUDIO PROFUNDO (Deep Work)**\n• Duración: 90 minutos sin interrupciones.\n• Objetivo: Aprovechar tu energía al máximo.\n• Pasos:\n  1. Elige un tema desafiante.\n  2. Apaga notificaciones y celular.\n  3. Trabaja en bloques de 50 min + 10 min de pausa activa.\n  4. Al final, escribe 3 cosas que aprendiste.",
        "triste": "😔 **TÉCNICA: MICRO-LOGROS**\n• Divide tu tarea en pasos muy pequeños.\n• Cada logro, descanso de 2 minutos.\n• Usa la regla de los 2 minutos.\n• Alarma cada 25 minutos.\n• Bonus: música lo-fi.",
        "estresado": "🧘 **TÉCNICA: POMODORO RELAJADO**\n• Ciclo: 25 min estudio + 5 min respiración.\n• Después de 4 ciclos, descanso 15 min.\n• Haz lista de máx. 3 tareas.\n• Mindfulness antes de empezar.",
        "enojado": "😤 **TÉCNICA: REENCUADRE Y DESCARGA**\n• Escribe lo que te molesta y rompe el papel.\n• Respiración 4-7-8 durante 5 min.\n• Ejercicio ligero (30 saltos).\n• Estudia con método Cornell.",
        "cansado": "💤 **TÉCNICA: ESTUDIO ACTIVO CON SIESTA**\n• Micro-siesta de 10-20 min.\n• Toma agua fría y estírate.\n• Método Feynman.\n• Bloques de 20 min + 5 min pausa.",
        "ansioso": "🌿 **TÉCNICA: CALMA Y ORGANIZACIÓN**\n• Lista de tareas con prioridad.\n• Pomodoro 15/5.\n• Método GTD.\n• Música instrumental."
    }
    return tecnicas.get(emocion, "🧠 **Técnica general:** Prueba Pomodoro de 25/5 y respiración profunda.")

def obtener_config_temporizador(emocion):
    """Retorna (duracion_estudio, duracion_descanso, ciclos_sugeridos) según la emoción."""
    configs = {
        "feliz": (50, 10, 4),
        "triste": (15, 5, 2),
        "estresado": (25, 5, 4),
        "enojado": (20, 5, 3),
        "cansado": (20, 5, 2),
        "ansioso": (15, 5, 3)
    }
    return configs.get(emocion, (25, 5, 4))

def recomendar_recurso(emocion):
    recursos = {
        "feliz": "📺 Video: 'Deep Work' en YouTube.\n📖 Libro: 'Deep Work' de Cal Newport.",
        "triste": "🎥 Video motivador: 'El poder de los pequeños hábitos'.\n📝 Diario de gratitud.",
        "estresado": "🎧 Meditación guiada: 'Mindful Study Session'.\n📱 App: Forest.",
        "enojado": "🏋️‍♂️ Ejercicio: 10 min de saltos.\n📻 Podcast: 'Resiliencia emocional'.",
        "cansado": "💡 Técnica: 'Siesta de poder' + café.\n📺 Video: 'Cómo mantener la energía'.",
        "ansioso": "📓 Bullet Journal.\n🌐 Web: 'Noisli' para sonidos."
    }
    return recursos.get(emocion, "📘 Prueba técnicas de respiración y organización.")