from flask import Flask, request, send_file, jsonify, after_this_request
from flask_cors import CORS
from flask_talisman import Talisman
import yt_dlp
import os
import uuid
import subprocess

app = Flask(__name__)
CORS(app)

# --- INICIO: Configuración de Seguridad ---
# Inicializa Talisman, pero deshabilita su propia gestión de CSP.
# Lo usaremos para otros encabezados de seguridad, pero manejaremos la CSP manualmente.
talisman = Talisman(app, content_security_policy=None, force_https=False)

# Política de Seguridad de Contenido (CSP) definida como un string.
# Este encabezado anulará las políticas inyectadas por extensiones del navegador.
CSP_HEADER = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; "
    "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com; "
    "font-src https://cdnjs.cloudflare.com;"
)
# NOTE: Global state is used here for simplicity as per your original code.
# In a production app with multiple users, you should store progress 
# in a database/dictionary keyed by a unique request ID.
progress_data = {"progress": 0, "status": "idle"}

def progress_hook(d):
    """Callback to update download progress."""
    if d['status'] == 'downloading':
        percent_str = d.get('_percent_str', '0%').replace('%', '')
        try:
            # Remove ANSI color codes if present
            clean_percent = float(percent_str.strip().split()[-1])
            progress_data["progress"] = clean_percent
            progress_data["status"] = "downloading"
        except Exception:
            pass
    elif d['status'] == 'finished':
        progress_data["progress"] = 100
        progress_data["status"] = "processing"

@app.route('/')
def index():
    """Sirve el archivo HTML de la interfaz."""
    # Añadimos el encabezado CSP manualmente a la respuesta de la página principal.
    # Esto es crucial para que el navegador reciba nuestras reglas.
    @after_this_request
    def add_security_headers(response):
        response.headers['Content-Security-Policy'] = CSP_HEADER
        return response
        
    # Se corrige la ruta para apuntar a la carpeta 'frontend'.
    return send_file('frontend/index.html')

@app.route('/progress')
def get_progress():
    return jsonify(progress_data)

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')
    t_start = data.get('start') # Expected format: "00:00:10" or seconds
    t_end = data.get('end')     # Expected format: "00:00:20" or seconds

    if not url or not t_start or not t_end:
        return jsonify({"error": "Missing url, start, or end parameters"}), 400

    # Create temp directory if it doesn't exist
    temp_dir = "tmp"
    os.makedirs(temp_dir, exist_ok=True)

    output_id = str(uuid.uuid4())
    # We use a template for yt-dlp so it handles extensions automatically
    temp_path_template = os.path.join(temp_dir, f"{output_id}.%(ext)s")
    final_video_path = os.path.join(temp_dir, f"{output_id}_cut.mp4")

    ydl_opts = {
        "outtmpl": temp_path_template,
        "progress_hooks": [progress_hook],
        # Prefer MP4 for better compatibility, fallback to best available
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "noplaylist": True
    }

    downloaded_file = None

    try:
        # 1. Download Video
        progress_data["progress"] = 0
        progress_data["status"] = "starting"
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded_file = ydl.prepare_filename(info)

        # 2. Cut Video using FFmpeg
        progress_data["status"] = "cutting"
        
        # Using subprocess is safer than os.system
        cmd = [
            "ffmpeg", "-y",             # Overwrite output
            "-i", downloaded_file,      # Input file
            "-ss", str(t_start),        # Start time
            "-to", str(t_end),          # End time
            "-c:v", "libx264",          # Re-encode video to H.264 (accurate cutting)
            "-c:a", "aac",              # Re-encode audio to AAC
            "-strict", "experimental",
            final_video_path
        ]
        
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # 3. Schedule Cleanup (delete files after sending)
        @after_this_request
        def remove_files(response):
            try:
                if downloaded_file and os.path.exists(downloaded_file):
                    os.remove(downloaded_file)
                if os.path.exists(final_video_path):
                    os.remove(final_video_path)
            except Exception as e:
                print(f"Error cleaning up files: {e}")
            return response

        # 4. Send File
        return send_file(
            final_video_path, 
            as_attachment=True, 
            download_name=f"clip_{output_id}.mp4"
        )

    except Exception as e:
        # Clean up if something failed before the response
        if downloaded_file and os.path.exists(downloaded_file):
            os.remove(downloaded_file)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Ensure ffmpeg is installed on the system!
    app.run(port=5000, debug=True)