import cv2
import os
from datetime import datetime
from ultralytics import YOLO
from collections import Counter, deque
import mediapipe as mp
from fer import FER

# --- CONSTANTES Y DICCIONARIOS ---
# (Esta sección estaba perfecta, no se toca)
OBJECT_TRANSLATION = {
    'person': 'Persona', 'bicycle': 'Bicicleta', 'car': 'Coche', 'motorcycle': 'Motocicleta', 'airplane': 'Avión',
    'bus': 'Autobús', 'train': 'Tren', 'truck': 'Camión', 'boat': 'Barco', 'traffic light': 'Semáforo',
    'fire hydrant': 'Boca de incendios', 'stop sign': 'Señal de stop', 'parking meter': 'Parquímetro', 'bench': 'Banco',
    'bird': 'Pájaro', 'cat': 'Gato', 'dog': 'Perro', 'horse': 'Caballo', 'sheep': 'Oveja', 'cow': 'Vaca',
    'elephant': 'Elefante', 'bear': 'Oso', 'zebra': 'Cebra', 'giraffe': 'Jirafa', 'backpack': 'Mochila',
    'umbrella': 'Paraguas', 'handbag': 'Bolso', 'tie': 'Corbata', 'suitcase': 'Maleta', 'frisbee': 'Frisbee',
    'skis': 'Esquís', 'snowboard': 'Tabla de snow', 'sports ball': 'Pelota', 'kite': 'Cometa',
    'baseball bat': 'Bate de béisbol', 'baseball glove': 'Guante de béisbol', 'skateboard': 'Monopatín',
    'surfboard': 'Tabla de surf', 'tennis racket': 'Raqueta de tenis', 'bottle': 'Botella', 'wine glass': 'Copa de vino',
    'cup': 'Taza', 'fork': 'Tenedor', 'knife': 'Cuchillo', 'spoon': 'Cuchara', 'bowl': 'Cuenco',
    'banana': 'Plátano', 'apple': 'Manzana', 'sandwich': 'Sándwich', 'orange': 'Naranja', 'broccoli': 'Brócoli',
    'carrot': 'Zanahoria', 'hot dog': 'Perrito caliente', 'pizza': 'Pizza', 'donut': 'Dona', 'cake': 'Pastel',
    'chair': 'Silla', 'couch': 'Sofá', 'potted plant': 'Planta en maceta', 'bed': 'Cama', 'dining table': 'Mesa de comedor',
    'toilet': 'Inodoro', 'tv': 'Televisión', 'laptop': 'Portátil', 'mouse': 'Ratón', 'remote': 'Control remoto',
    'keyboard': 'Teclado', 'cell phone': 'Móvil', 'microwave': 'Microondas', 'oven': 'Horno', 'toaster': 'Tostadora',
    'sink': 'Fregadero', 'refrigerator': 'Nevera', 'book': 'Libro', 'clock': 'Reloj', 'vase': 'Jarrón',
    'scissors': 'Tijeras', 'teddy bear': 'Oso de peluche', 'hair drier': 'Secador de pelo', 'toothbrush': 'Cepillo de dientes'
}
OUTPUT_FOLDER = 'output'
EMOTION_MAP = { 'happy': 'Feliz', 'sad': 'Triste', 'angry': 'Enojado', 'neutral': 'Neutro', 'fear': 'Temeroso', 'surprise': 'Sorprendido', 'disgust': 'Disgustado' }
EMOTION_ICONS = { 'happy': '😊', 'sad': '😔', 'angry': '😠', 'neutral': '😐', 'surprise': '😮', 'fear': '😱', 'disgust': '🤢' }


# --- INICIALIZACIÓN DE MODELOS ---
print("Cargando modelos...")
# CORRECCIÓN 1: Dejamos la inicialización original y correcta de FER
emotion_detector = FER(mtcnn=True)
object_detector_model = YOLO('models/yolov8n.pt')
mp_pose = mp.solutions.pose
pose_detector = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils
print("Modelos cargados exitosamente.")


# --- FUNCIONES DE ANÁLISIS ---

def predict_emotion_real(face_image):
    result = emotion_detector.detect_emotions(face_image)
    if not result:
        return None, 0.0
    emotions = result[0]["emotions"]
    dominant_emotion = max(emotions, key=emotions.get)
    confidence = emotions[dominant_emotion]
    # Se devuelve la confianza como un valor entre 0 y 1.
    return dominant_emotion, confidence

def interpret_static_pose(landmarks):
    descriptions = []
    try:
        # Puntos clave necesarios
        shoulder_l = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
        shoulder_r = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
        wrist_l = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value]
        wrist_r = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value]
        nose = landmarks[mp_pose.PoseLandmark.NOSE.value]
        mouth_l = landmarks[mp_pose.PoseLandmark.MOUTH_LEFT.value]
        mouth_r = landmarks[mp_pose.PoseLandmark.MOUTH_RIGHT.value]
        hip_l = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
        hip_r = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
        elbow_l = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value]
        elbow_r = landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value]

        # --- GESTOS ORIGINALES (REFINADOS) ---

        # Manos levantadas (por encima de los hombros)
        if wrist_l.y < shoulder_l.y and wrist_r.y < shoulder_r.y:
            descriptions.append("Manos levantadas")

        # Brazos cruzados
        torso_center_x = (shoulder_l.x + shoulder_r.x) / 2
        if (wrist_l.x > torso_center_x and wrist_r.x < torso_center_x):
            descriptions.append("Brazos cruzados")

        # Mano cerca de la cara (detección general)
        if abs(wrist_l.x - nose.x) < 0.2 and abs(wrist_l.y - nose.y) < 0.25:
             descriptions.append("Mano izquierda cerca de la cara")
        if abs(wrist_r.x - nose.x) < 0.2 and abs(wrist_r.y - nose.y) < 0.25:
             descriptions.append("Mano derecha cerca de la cara")

        # --- NUEVOS GESTOS DESCRIPTIVOS ---

        # Manos cubriendo la cara (más específico)
        if (abs(wrist_l.x - nose.x) < 0.15 and abs(wrist_l.y - nose.y) < 0.15 and
            abs(wrist_r.x - nose.x) < 0.15 and abs(wrist_r.y - nose.y) < 0.15):
            descriptions.append("Manos cubriendo la cara")
            # Para evitar redundancia, si se cubre la cara, quitamos "cerca de la cara"
            descriptions = [d for d in descriptions if "cerca de la cara" not in d]

        # Hombros encogidos / tensos
        mouth_center_y = (mouth_l.y + mouth_r.y) / 2
        if shoulder_l.y < mouth_center_y and shoulder_r.y < mouth_center_y:
            descriptions.append("Hombros encogidos")

        # Manos en las caderas
        # Verificamos si las muñecas están cerca de las caderas y los codos están "hacia afuera"
        if (abs(wrist_l.y - hip_l.y) < 0.15 and elbow_l.x < hip_l.x and
            abs(wrist_r.y - hip_r.y) < 0.15 and elbow_r.x > hip_r.x):
            descriptions.append("Manos en las caderas")
            
    except Exception:
        # Si falta algún punto clave, simplemente no devolvemos nada.
        pass
    
    # Devuelve una lista de descripciones únicas para evitar duplicados
    return list(set(descriptions))
# --- FUNCIÓN PRINCIPAL DE PROCESAMIENTO ---

def process_video_file(filepath, analysis_dir_name):
    session_output_path = os.path.join(OUTPUT_FOLDER, analysis_dir_name)
    os.makedirs(session_output_path, exist_ok=True)
    
    cap = cv2.VideoCapture(filepath)
    if not cap.isOpened(): return None

    frame_count, total_frames_processed = 0, 0
    emotion_histogram, total_confidence = Counter(), 0
    captured_frames, total_objects_detected, total_body_language = [], Counter(), Counter()
    wrist_l_history_y, wrist_r_history_y = deque(maxlen=5), deque(maxlen=5)
    FLAPPING_THRESHOLD = 0.05
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    while cap.isOpened():
        # (El bucle while estaba perfecto, no se toca)
        ret, frame = cap.read()
        if not ret: break
        frame_count += 1
        if frame_count % 15 == 0:
            total_frames_processed += 1
            object_results = object_detector_model(frame, verbose=False)
            detected_objects_in_frame = [object_detector_model.names[int(c)] for r in object_results for c in r.boxes.cls]
            total_objects_detected.update(detected_objects_in_frame)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
            detected_emotion_in_frame = None
            for (x, y, w, h) in faces:
                face_roi_color = frame[y:y+h, x:x+w]
                emotion, confidence = predict_emotion_real(face_roi_color)
                if emotion and emotion in EMOTION_MAP:
                    detected_emotion_in_frame = emotion
                    emotion_histogram.update([emotion])
                    total_confidence += confidence
                    break
            detected_pose_in_frame = []
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pose_results = pose_detector.process(frame_rgb)
            if pose_results.pose_landmarks:
                mp_drawing.draw_landmarks(frame, pose_results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                landmarks = pose_results.pose_landmarks.landmark
                detected_pose_in_frame.extend(interpret_static_pose(landmarks))
                wrist_l_y, wrist_r_y = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y
                if len(wrist_l_history_y) > 2 and ((wrist_l_y > max(wrist_l_history_y) + FLAPPING_THRESHOLD) or (wrist_l_y < min(wrist_l_history_y) - FLAPPING_THRESHOLD)):
                    detected_pose_in_frame.append("Aleteo de brazos")
                wrist_l_history_y.append(wrist_l_y)
                wrist_r_history_y.append(wrist_r_y)
                if not detected_pose_in_frame: detected_pose_in_frame.append("Postura neutra")
                total_body_language.update(set(detected_pose_in_frame))
            output_filename = f"frame_{total_frames_processed}.jpg"
            output_path = os.path.join(session_output_path, output_filename)
            cv2.imwrite(output_path, frame)
            captured_frames.append({
                'image_url': f'/output/{analysis_dir_name}/{output_filename}', 'timestamp': f"{int(frame_count/30)}s",
                'emotion': detected_emotion_in_frame, 'emotion_es': EMOTION_MAP.get(detected_emotion_in_frame, 'N/A'),
                'objects': detected_objects_in_frame, 'body_language': detected_pose_in_frame
            })

    cap.release()
    
    # --- CÁLCULO FINAL DE RESULTADOS ---
    total_detections = sum(emotion_histogram.values())
    
    if total_detections > 0:
        # Si se detectaron emociones, calcúlalas
        dominant_emotion = emotion_histogram.most_common(1)[0][0]
        dominant_percentage = (emotion_histogram[dominant_emotion] / total_detections) * 100
        avg_confidence = (total_confidence / total_detections) * 100
    else:
        # Si no se detectó nada, establece los valores por defecto
        dominant_emotion, dominant_percentage, avg_confidence = 'neutral', 0, 0

    # --- COMPROBACIÓN DE CALIDAD (AHORA EN EL LUGAR CORRECTO) ---
    # Esta sección ahora se ejecuta SIEMPRE, después de que 'avg_confidence' haya sido calculado.
    analysis_quality_message = None
    if avg_confidence < 25:
       analysis_quality_message = "La calidad del video o la visibilidad del rostro fue baja. Para obtener resultados más precisos, intenta grabar un video donde la cara del niño/a se vea claramente y de frente."

    # El return permanece igual
    return {
        'dominant_emotion_data': {'emotion_raw': dominant_emotion, 'emotion_es': EMOTION_MAP.get(dominant_emotion, 'Desconocida'), 'icon': EMOTION_ICONS.get(dominant_emotion, '❓'), 'percentage': dominant_percentage},
        'total_frames': frame_count,
        'avg_confidence': avg_confidence,
        'analysis_quality_message': analysis_quality_message,
        'emotion_histogram': {EMOTION_MAP.get(e, e): v for e, v in emotion_histogram.items()},
        'frames': captured_frames,
        'object_summary': {OBJECT_TRANSLATION.get(obj, obj): count for obj, count in total_objects_detected.most_common(5)},
        'body_language_summary': dict(total_body_language.most_common(3))
    }