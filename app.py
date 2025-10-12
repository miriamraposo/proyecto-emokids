import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime
import json
# Importamos nuestras funciones de los otros archivos
import video_processor
import recommendations
import requests


# --- CONFIGURACIÓN DE LA APLICACIÓN ---
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


   # !! IMPORTANTE: Reemplaza esta URL por la URL de tu Webhook de n8n !!
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/d6f8a223-e737-458d-b0dc-e713222faeac" # Ejemplo, usa la tuya

def notify_n8n(data_to_send):
        """Envía los resultados del análisis al webhook de n8n."""
        try:
            # No enviamos los 'frames' a n8n para que el payload sea ligero
            data_to_send.pop('frames', None)
            
            headers = {"Content-Type": "application/json"}
            response = requests.post(N8N_WEBHOOK_URL, json=data_to_send, headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ Notificación a n8n enviada exitosamente.")
            else:
                print(f"❌ Error al notificar a n8n: {response.status_code} - {response.text}")

        except Exception as e:
            print(f"❌ Excepción al notificar a n8n: {e}")

# --- RUTAS DE LA APLICACIÓN ---



@app.route('/')
def home():
    """Muestra la página principal."""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_video():
    """
    Endpoint para recibir un video, procesarlo y devolver los resultados.
    """
    if 'video' not in request.files:
        return jsonify({'error': 'No se encontró el archivo de video.'}), 400

    video_file = request.files['video']
    if video_file.filename == '':
        return jsonify({'error': 'No se seleccionó ningún archivo.'}), 400
    
    # Datos del formulario
    child_name = request.form.get('name', 'Niño/a')
    situation = request.form.get('situation', 'sin contexto')
    condition = request.form.get('condition', 'sin condición')
    user_email = request.form.get('email', 'email.de.prueba@ejemplo.com')

    # Guardar el video de forma segura
    filename = secure_filename(video_file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    video_file.save(filepath)
   

    # Procesar el video
    analysis_dir_name = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    analysis_results = video_processor.process_video_file(filepath, analysis_dir_name)

    # Limpiar el video subido después de procesarlo
    os.remove(filepath)

    if analysis_results is None:
        return jsonify({'error': 'Error al procesar el video.'}), 500

    # Obtener recomendaciones (Esta parte estaba perfecta)
    dominant_emotion = analysis_results['dominant_emotion_data']['emotion_raw']
    basic_recs = recommendations.get_basic_recommendations(condition)
    object_summary = analysis_results.get('object_summary', {})
    body_language_summary = analysis_results.get('body_language_summary', {})
    
    gemini_recs = recommendations.get_recommendations_from_gemini(
        dominant_emotion, situation, condition, object_summary, body_language_summary
    )

    all_recs = basic_recs + gemini_recs

  
    # Combinar todos los resultados en una única respuesta JSON
    final_response = {
        'child_name': child_name,                     # <-- AÑADE ESTA LÍNEA
        'user_email': user_email,                     # <-- AÑADE ESTA LÍNEA
        'dominant_emotion': analysis_results['dominant_emotion_data'],
        'total_frames': analysis_results['total_frames'],
        'avg_confidence': analysis_results['avg_confidence'],
        'emotion_histogram': analysis_results['emotion_histogram'],
        'frames': analysis_results['frames'],
        'object_summary': analysis_results.get('object_summary', {}),
        'body_language_summary': body_language_summary, # Añadimos el resumen del lenguaje corporal
        'recommendations': all_recs,
        'report_id': analysis_dir_name
    }

    # --- INICIO DEL NUEVO CÓDIGO PARA GUARDAR EL REPORTE ---
    # Creamos la ruta completa para el archivo JSON dentro de la carpeta de la sesión
    report_filename = 'reporte_completo.json'
    report_path = os.path.join(app.config['OUTPUT_FOLDER'], analysis_dir_name, report_filename)
    
    # Guardamos el diccionario 'final_response' en el archivo JSON
    try:
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(final_response, f, ensure_ascii=False, indent=4)
        print(f"✅ Reporte completo guardado exitosamente en: {report_path}")
    except Exception as e:
        print(f"❌ Error al guardar el reporte JSON: {e}")
    # --- FIN DEL NUEVO CÓDIGO ---
    
    return jsonify(final_response)




@app.route('/output/<path:filepath>')
def serve_output_file(filepath):
    return send_from_directory(app.config['OUTPUT_FOLDER'], filepath)

# =========================================================
# NUEVA RUTA SOLO PARA NOTIFICAR A N8N (CORREGIDA)
# =========================================================
@app.route('/notify/<report_id>', methods=['POST'])
def notify_endpoint(report_id):
    report_path = os.path.join(app.config['OUTPUT_FOLDER'], report_id, 'reporte_completo.json')
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            report_data = json.load(f)
        
        # ¡¡¡ESTA ES LA LÍNEA QUE FALTABA!!!
        notify_n8n(report_data)
            
        return jsonify({'status': 'success', 'message': 'Notificación a n8n enviada.'}), 200
    except FileNotFoundError:
        return jsonify({'status': 'error', 'message': 'Reporte no encontrado.'}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error interno: {e}'}), 500
        
if __name__ == '__main__':
    app.run(debug=True)
        

