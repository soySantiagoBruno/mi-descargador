# YouTube Clipper

Aplicación web para descargar y recortar fragmentos de videos de YouTube directamente desde el navegador. La interfaz permite especificar una URL de YouTube y los tiempos de inicio y fin para generar un clip de video en formato MP4.

## Características

- **Interfaz Web Sencilla**: Pega una URL, define los tiempos y descarga.
- **Barra de Progreso en Tiempo Real**: Muestra el estado de la descarga y el procesamiento del video.
- **Recorte Preciso**: Utiliza **FFmpeg** para recortar los videos con exactitud.
- **Backend en Python**: Construido con Flask, es ligero y fácil de ejecutar.
- **Sin Dependencias Complejas**: No requiere bases de datos ni configuraciones complicadas.

## Tecnologías Utilizadas

- **Backend**:
  - [Python](https://www.python.org/)
  - [Flask](https://flask.palletsprojects.com/) (para el servidor web)
  - [yt-dlp](https://github.com/yt-dlp/yt-dlp) (para descargar el video de YouTube)
  - [Flask-Talisman](https://github.com/Google/flask-talisman) (para cabeceras de seguridad)

- **Frontend**:
  - HTML5
  - [Tailwind CSS](https://tailwindcss.com/) (para el diseño y los estilos)
  - JavaScript (para la interactividad y la comunicación con el backend)

## Prerrequisitos

Antes de empezar, asegúrate de tener instalado lo siguiente en tu sistema:

1.  **Python 3.7+**: Puedes descargarlo desde [python.org](https://www.python.org/downloads/).
2.  **FFmpeg**: Esta es una dependencia **crucial** para el recorte de video.
    - **Instrucciones de instalación**: Visita [ffmpeg.org](https://ffmpeg.org/download.html).
    - **Verificación**: Después de instalarlo, abre una terminal y ejecuta el comando `ffmpeg -version`. Si muestra la versión, está instalado correctamente y disponible en el PATH de tu sistema.

## Instalación

Sigue estos pasos para poner en marcha el proyecto:

1.  **Clona el repositorio (o descarga los archivos):**
    ```bash
    git clone https://github.com/tu-usuario/tu-repositorio.git
    cd tu-repositorio
    ```

2.  **Crea un entorno virtual (recomendado):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    ```

3.  **Instala las dependencias de Python:**
    El archivo `requirements.txt` contiene todas las librerías necesarias.
    ```bash
    pip install -r requirements.txt
    ```

## Cómo Ejecutar la Aplicación

1.  **Inicia el servidor de Flask:**
    Desde la carpeta raíz del proyecto, ejecuta:
    ```bash
    python backend.py
    ```
    El servidor se iniciará en modo de depuración en el puerto 5000.

2.  **Abre la aplicación en tu navegador:**
    Abre tu navegador web y ve a la siguiente dirección:
    ```
    http://localhost:5000
    ```

3.  **¡Listo!** Ahora puedes pegar una URL de YouTube, definir los tiempos de inicio y fin, y descargar tu clip. Los archivos temporales se crean en una carpeta `tmp/` y se eliminan automáticamente después de la descarga.