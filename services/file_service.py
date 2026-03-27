import os
import uuid
from datetime import datetime
from utils.logger import get_logger

logger = get_logger("services.file_service")

INPUT_DIR = "assets/input"
OUTPUT_DIR = "assets/output"

VIDEO_EXTENSIONS = (".mp4", ".mov", ".avi", ".mkv", ".webm")
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp")

def save_upload(file_data, filename):
    """Guarda un archivo subido en el directorio de entrada."""
    try:
        if not os.path.exists(INPUT_DIR):
            os.makedirs(INPUT_DIR)
            
        # Generar un nombre único para evitar colisiones
        ext = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(INPUT_DIR, unique_filename)
        
        with open(file_path, "wb") as f:
            f.write(file_data)
            
        logger.info(f"Archivo guardado en: {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"Error guardando archivo: {e}")
        raise e

def get_output_path(extension=".mp4"):
    """Genera una ruta de salida única (timestamp + sufijo aleatorio)."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = uuid.uuid4().hex[:6]
    return os.path.join(OUTPUT_DIR, f"output_{ts}_{suffix}{extension}")


def validate_video(file_path):
    """Validación básica de video."""
    ext = os.path.splitext(file_path)[1].lower()
    return ext in VIDEO_EXTENSIONS


def validate_image(file_path):
    """Validación básica de imagen."""
    ext = os.path.splitext(file_path)[1].lower()
    return ext in IMAGE_EXTENSIONS


def is_image_path(file_path):
    """True si la ruta tiene extensión de imagen."""
    return validate_image(file_path)


def is_video_path(file_path):
    """True si la ruta tiene extensión de video."""
    return validate_video(file_path)


def validate_media_upload(filename):
    """True si el nombre es video o imagen aceptados para la zona de media."""
    ext = os.path.splitext(filename)[1].lower()
    return ext in VIDEO_EXTENSIONS or ext in IMAGE_EXTENSIONS


def validate_audio(file_path):
    """Validación básica de audio."""
    valid_extensions = [".mp3", ".wav", ".aac", ".m4a"]
    ext = os.path.splitext(file_path)[1].lower()
    return ext in valid_extensions
