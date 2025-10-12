import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

EMOTION_MAP = { 'happy': 'Feliz', 'sad': 'Triste', 'angry': 'Enojado', 'neutral': 'Neutro', 'surprise': 'Sorprendido', 'disgust': 'Disgustado', 'fear': 'Temeroso' }

# --Añadimos un nuevo parámetro 'body_language_summary' ---
def get_recommendations_from_gemini(emotion, context, condition, object_summary, body_language_summary):
    """
    Genera recomendaciones personalizadas usando la API de Gemini.
    """
    model = genai.GenerativeModel( "models/gemini-flash-latest")

    # Convertimos los resúmenes en texto legible para el prompt
    object_list_str = ", ".join(object_summary.keys()) if object_summary else "ninguno detectado"
    # NUEVO: Hacemos lo mismo para el lenguaje corporal
    body_language_str = ", ".join(body_language_summary.keys()) if body_language_summary else "ninguno destacable"

    # -Actualizamos el prompt para incluir el lenguaje corporal ---
    prompt = f"""
    Eres un asistente profesional para padres y educadores que apoya a niños con desafíos en la comunicación. Tu objetivo es proporcionar consejos empáticos y prácticos, no clínicos.

    Un padre o educador ha solicitado recomendaciones basadas en el siguiente análisis de video de un niño:
    - Emoción dominante detectada: {EMOTION_MAP.get(emotion, 'desconocida')}
    - Contexto de la situación (descrito por el usuario): "{context}"
    - Condición de comunicación del niño: {condition}
    - Objetos clave detectados en el video: {object_list_str}
    - Lenguaje corporal observado: {body_language_str}

    Basado en TODA esta información (emoción, contexto, condición, objetos Y LENGUAJE CORPORAL), genera 3 o 4 consejos concisos y prácticos. Las recomendaciones deben ser:
    1. Enfocadas en la acción (qué hacer).
    2. Evitar la jerga técnica o clínica.
    3. Ser empáticas y positivas.
    4. Considerar cómo el lenguaje corporal y los objetos pueden estar influyendo en la emoción del niño.

    Escribe la respuesta en formato de lista JSON, donde cada elemento tiene un 'title' y un 'text'.
    """
    try:
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '')
        recommendations = json.loads(cleaned_response)
        return recommendations
    except Exception as e:
        print(f"Error al generar recomendaciones con Gemini: {e}")
        return [{
            "title": "Error al generar recomendaciones",
            "text": "No pudimos generar recomendaciones personalizadas. Por favor, inténtalo de nuevo más tarde."
        }]



def get_basic_recommendations(condition):
    """
    Proporciona recomendaciones básicas predefinidas según la condición.
    """
    recs = {
        'TEA': [
            {"title": "Comunicación Clara", "text": "Utiliza frases cortas y claras. Apoya tus palabras con gestos o imágenes para reducir la ambigüedad."},
            {"title": "Establece una Rutina", "text": "La previsibilidad ayuda a los niños con TEA. Mantén rutinas diarias para que sepan qué esperar, lo que reduce la ansiedad."}
        ],
        'TDHA': [
            {"title": "Manejo del Entorno", "text": "Minimiza las distracciones en el entorno. Un espacio tranquilo y ordenado puede ayudar a mantener la concentración."},
            {"title": "Instrucciones Simples", "text": "Divide las tareas grandes en pasos más pequeños. Da una instrucción a la vez y espera a que la complete antes de dar la siguiente."}
        ],
        'Otro': [
            {"title": "Observación y Registro", "text": "Observa con atención cómo reacciona el niño a diferentes estímulos y situaciones. Lleva un registro de los comportamientos para encontrar patrones."}
        ]
    }
    return recs.get(condition, [])