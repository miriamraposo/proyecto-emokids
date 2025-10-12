🧠❤️ **Herramienta EmoKids**

Herramienta EmoKids es una aplicación web diseñada para ayudar a padres y educadores a comprender y apoyar la comunicación emocional en niños. A través del análisis de video, la herramienta analiza de forma integral la comunicación no verbal del niño, combinando **expresiones faciales, lenguaje corporal** y los objetos de su entorno para ofrecer recomendaciones personalizadas y prácticas.

🌟 **Características Principales**

*   **Análisis de Video Integral:** Procesa archivos de video para detectar rostros, analizar emociones, identificar objetos contextuales y analizar la postura corporal fotograma a fotograma.

*   **Detección Emocional:** Identifica emociones clave como felicidad, tristeza, enojo, sorpresa, disgusto, miedo y neutralidad.

*  **Análisis de Lenguaje Corporal:** Identifica gestos y posturas clave como el **aleteo de brazos (*stimming*)**, brazos cruzados, manos levantadas o cerca del rostro. Esto proporciona un contexto crucial que enriquece la interpretación de la emoción facial.

*  **Reporte Detallado:** Genera un informe completo que incluye un resumen del análisis, un histograma emocional, los gestos más frecuentes y una galería de fotogramas clave con toda la información detectada.

*  **Recomendaciones Personalizadas:** Utiliza la API de Gemini de Google para ofrecer consejos específicos basados en la **emoción, el lenguaje corporal observado, los objetos presentes** y la condición de comunicación del niño (ej. TEA, TDAH).

*  **Consejos Fundamentales:** Incluye recomendaciones predefinidas y específicas para cada condición de comunicación, proporcionando una base sólida de apoyo.

*  **Interfaz Intuitiva:** Interfaz de usuario limpia y fácil de usar para cargar videos, ingresar datos contextuales y visualizar los resultados del análisis.

La aplicación combina múltiples técnicas de visión por computadora para detectar emociones, posturas y objetos, y luego utiliza un modelo de lenguaje avanzado (LLM) para generar consejos contextuales.

⚙️ **Tecnologías Utilizadas**

*   **Backend:** Python, Flask
*   **Visión por Computadora:**
    *   OpenCV: Detección inicial de rostros y procesamiento de video.
    *   FER: Reconocimiento de emociones faciales.
    *   Ultralytics YOLOv8: Detección de objetos en tiempo real para análisis de contexto.
    *   **MediaPipe (de Google):** Para la estimación de pose corporal en tiempo real, identificando los puntos clave del cuerpo para analizar gestos y posturas.
*   **IA Generativa:**
    *   Google Gemini API: Generación de recomendaciones personalizadas.
*   **Frontend:** HTML5, CSS3, JavaScript (Vanilla).

*   **Automatizaciones  y Notificaciones:**
    *  n8n.io (Self-Hosted):Plataforma de automatización de flujos de trabajo utilizada para orquestar    el  envío de reportes por correo electrónico.
       Webhook: El puente de comunicación entre la aplicación Flask y el workflow de n8n, permitiendo iniciar el proceso de notificación de forma segura.
       SMTP: Protocolo estándar utilizado para el envío de los correos electrónicos desde el workflow de n8n, asegurando compatibilidad con cualquier proveedor de email.


🛠️ **Instalación y Puesta en Marcha**

Sigue estos pasos cuidadosamente para configurar y ejecutar el proyecto.

**1. Requisito Fundamental: Versión de Python**

Es absolutamente crucial tener **Python 3.11** instalado en tu sistema. Es absolutamente crucial tener Python 3.11 instalado en tu sistema. El ecosistema de librerías de Inteligencia Artificial de este proyecto (Fer, MediaPipe, Ultralytics) depende de versiones muy específicas de TensorFlow y otras librerías base.
Para garantizar una instalación estable y evitar los complejos conflictos de dependencias que son comunes en este campo, se requiere Python 3.11. No se ha verificado la compatibilidad con Python 3.12 o superior, por lo que su uso podría causar errores durante la instalación.

**2. Clonar el Repositorio**
```bash
git clone <URL_DEL_REPOSITORIO>
cd PROYECTO_IMAGENES
```

**3. Crear y Activar el Entorno Virtual**

Es fundamental crear un entorno virtual usando tu instalación de Python 3.11.
```bash
# Comando para Windows usando el lanzador de Python
py -3.11 -m venv .venv

# Activar el entorno en Windows (PowerShell/CMD)
.\.venv\Scripts\Activate
```

**4. Instalar las Dependencias**

Todas las librerías necesarias con sus versiones compatibles están en el archivo `requirements.txt`.
```bash
# Asegúrate de que tu entorno (.venv) esté activado
pip install -r requirements.txt
```

**5. Configurar las Variables de Entorno**

Necesitas una clave de API de Google Gemini para que las recomendaciones funcionen.

1.  Crea un archivo llamado `.env` en la raíz del proyecto.
2.  Añade tu clave de API dentro de ese archivo de la siguiente manera:
    ```
    GOOGLE_API_KEY="AIzaSy...TU_CLAVE_AQUI"
    ```

🚀 **Cómo Usar la Aplicación**

1.  **Iniciar el Servidor:** Con tu entorno virtual activado, ejecuta el siguiente comando en la terminal:
    ```bash
    python app.py
    ```
2.  **Abrir en el Navegador:** Abre tu navegador web y ve a la dirección que aparece en la terminal (generalmente `http://127.0.0.1:5000`).
3.  **Seguir los Pasos en la Interfaz:**
    *   **Paso 1:** Carga un archivo de video.
    *   **Paso 2:** Completa el formulario con el nombre del niño, el contexto de la situación y la condición de comunicación.
    *   **Paso 3:** Haz clic en "Iniciar Análisis" y espera a que el procesamiento termine.
    *   **Paso 4:** Revisa los resultados, que incluirán la emoción dominante, el lenguaje corporal, los objetos detectados y las recomendaciones personalizadas.


* 🔌**Integración Opcional: Notificaciones por Email con n8n**

La aplicación incluye una funcionalidad para enviar el reporte del análisis por correo electrónico. Esta característica se gestiona a través de [n8n.io](https://n8n.io/), una plataforma de automatización de flujos de trabajo.

Para activar esta función, necesitas tener tu propia instancia de n8n (Cloud o Self-Hosted) y configurar un workflow simple que reciba los datos.

* **Pasos para la Conexión**

* 1️⃣ **Crea un Workflow en n8n**
- El workflow debe comenzar con un nodo **Webhook**.  
- Al activarlo, n8n te proporcionará una **URL de Webhook**. Cópiala.

* 2️⃣ **Configura el Endpoint en EmoKids**
1. Abre el archivo `app.py`.
2. Busca la variable `N8N_WEBHOOK_URL` cerca del principio del archivo.
3. Pega la URL de tu Webhook de n8n entre las comillas:


* **!! IMPORTANTE: Reemplaza esta URL por la URL de tu Webhook de n8n !!**
N8N_WEBHOOK_URL = "URL_DE_TU_WEBHOOK_DE_N8N_AQUI"
3️⃣ **Construye el Flujo en n8n**

El workflow básico recomendado es:
Webhook → Edit Fields (para componer el HTML del correo) → Send Email (usando SMTP o un nodo de Gmail).

**Nota:** Este README no cubre la instalación y configuración de n8n. Para ello, consulta la documentación oficial de n8n.



📂 **Estructura del Proyecto**
```
/PROYECTO_IMAGENES
|
|-- app.py                   # Servidor principal de Flask y manejo de rutas.
|-- video_processor.py       # Lógica de procesamiento (OpenCV, FER, YOLO, MediaPipe).
|-- recommendations.py       # Lógica para generar recomendaciones (Gemini API).
|-- requirements.txt         # Lista de dependencias de Python.
|-- .env                     # Archivo para claves de API (¡IMPORTANTE!).
|
|-- /models/
|   |-- yolov8n.pt           # Modelo pre-entrenado de YOLOv8.
|
|-- /templates/
|   |-- index.html           # Interfaz de usuario (frontend).
|
|-- /static/
|   |-- style.css            # Archivo de estilos.
|
|-- /uploads/                # Carpeta para videos subidos (temporal).
|-- /output/                 # Carpeta para fotogramas y reportes generados.
|
|-- README.md                # Este archivo.
```

🤝 **Contribución**

¡Las contribuciones son bienvenidas! Si encuentras un error o tienes una idea para mejorar, no dudes en abrir un *issue* o enviar un *pull request*.