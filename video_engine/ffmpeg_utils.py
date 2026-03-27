"""Utilidades para comprobar FFmpeg en el sistema y mensajes de error claros."""

import shutil
import subprocess
from typing import Optional

from utils.logger import get_logger

logger = get_logger("video_engine.ffmpeg_utils")

FFMPEG_NOT_FOUND_MSG = (
    "FFmpeg no está instalado o no está en el PATH del sistema. "
    "Instálalo desde https://ffmpeg.org y reinicia la terminal."
)


def find_ffmpeg() -> Optional[str]:
    """Devuelve la ruta al ejecutable `ffmpeg` o None si no está disponible."""
    return shutil.which("ffmpeg")


def ensure_ffmpeg_available() -> str:
    """
    Comprueba que ffmpeg exista. Devuelve la ruta al binario.
    Lanza RuntimeError con mensaje claro si falta.
    """
    path = find_ffmpeg()
    if not path:
        logger.error("ffmpeg no encontrado en PATH")
        raise RuntimeError(FFMPEG_NOT_FOUND_MSG)
    return path


def format_ffmpeg_error(exc: BaseException) -> str:
    """
    Convierte una excepción (MoviePy/subprocess) en mensaje legible para la UI.
    Detecta fallos típicos relacionados con FFmpeg.
    """
    text = str(exc).strip()
    if not text:
        return "Error desconocido durante el procesamiento de video."

    lowered = text.lower()
    if "ffmpeg" in lowered or "encoder" in lowered or "codec" in lowered:
        return f"Error de FFmpeg: {text}"
    if "broken pipe" in lowered or "errno 32" in lowered:
        return (
            "El proceso de codificación falló (posible cierre prematuro de FFmpeg). "
            f"Detalle: {text}"
        )
    return text


def run_ffmpeg_version_check() -> bool:
    """Ejecuta `ffmpeg -version` para verificar que el binario responde."""
    exe = find_ffmpeg()
    if not exe:
        return False
    try:
        subprocess.run(
            [exe, "-version"],
            capture_output=True,
            check=True,
            timeout=10,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as e:
        logger.warning("ffmpeg -version falló: %s", e)
        return False
