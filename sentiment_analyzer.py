from textblob import TextBlob
import re

def limpiar_texto(texto):
    texto = texto.lower().strip()
    texto = re.sub(r'[^\w\s]', '', texto)
    return texto

def detectar_emocion(texto):
    texto_limpio = limpiar_texto(texto)
    blob = TextBlob(texto_limpio)
    polaridad = blob.sentiment.polarity
    palabras = set(texto_limpio.split())

    feliz_clave = {"feliz", "alegre", "motivado", "genial", "bien", "excelente", "contento", "optimista", "felicidad"}
    # Eliminamos "mal" de triste_clave porque causa falsos positivos con "enojado"
    triste_clave = {"triste", "deprimido", "agotado", "sin ganas", "abatido", "desanimado", "tristeza", "cansancio"}
    estresado_clave = {"estresado", "presionado", "abrumado", "nervioso", "agobiado", "tenso", "estrés"}
    enojado_clave = {"enojado", "frustrado", "molesto", "harto", "irritado", "furioso", "enfadado", "frustración"}
    # Añadimos más variantes para cansado
    cansado_clave = {"cansado", "soñoliento", "fatigado", "sin energia", "agotado", "dormido", "cansancio",
                     "sin energía", "falta de energía", "baja energía", "energía", "sin fuerzas", "sin animo"}
    ansioso_clave = {"ansioso", "inquieto", "preocupado", "aprensivo", "ansiedad", "nerviosismo"}

    # Orden: más específicas primero
    if palabras & feliz_clave:
        return "feliz"
    if palabras & triste_clave:
        return "triste"
    if palabras & ansioso_clave:
        return "ansioso"
    if palabras & cansado_clave:
        return "cansado"
    if palabras & enojado_clave:
        return "enojado"
    if palabras & estresado_clave:
        return "estresado"

    # Si no hay palabras clave, usar polaridad
    if polaridad > 0.15:
        return "feliz"
    elif polaridad < -0.15:
        return "triste"
    else:
        return "estresado"