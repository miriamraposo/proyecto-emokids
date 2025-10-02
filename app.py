import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime

# Importamos nuestras funciones de los otros archivos
import video_processor
import recommendations

# --- CONFIGURACIÓN DE LA APLICACIÓN ---
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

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

    return jsonify(final_response)

@app.route('/output/<path:filepath>')
def serve_output_file(filepath):
    """Sirve los archivos generados (imágenes de fotogramas)."""
    return send_from_directory(app.config['OUTPUT_FOLDER'], filepath)

if __name__ == '__main__':
    app.run(debug=True)