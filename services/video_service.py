from video_engine import editor
from video_engine import ffmpeg_utils
from services import file_service
from utils.logger import get_logger

logger = get_logger("services.video_service")


def _reraise_processing(exc: BaseException) -> None:
    """Re-lanza con mensaje amigable para fallos de codificaci?n / FFmpeg."""
    if isinstance(exc, ValueError):
        raise exc
    raise RuntimeError(ffmpeg_utils.format_ffmpeg_error(exc)) from exc


def process_cut(video_path, start, end):
    """Orquesta el corte de video."""
    try:
        ffmpeg_utils.ensure_ffmpeg_available()
        if file_service.is_image_path(video_path):
            raise ValueError("El corte solo aplica a archivos de video, no a im?genes.")
        duration = editor.get_video_duration(video_path)
        if start < 0:
            raise ValueError("El tiempo de inicio no puede ser negativo.")
        if end <= start:
            raise ValueError("El tiempo de fin debe ser mayor que el de inicio.")
        if start >= duration:
            raise ValueError(
                f"El inicio ({start:.2f}s) debe ser menor que la duraci?n del video ({duration:.2f}s)."
            )
        if end > duration:
            raise ValueError(
                f"El fin ({end:.2f}s) no puede superar la duraci?n del video ({duration:.2f}s)."
            )
        output_path = file_service.get_output_path()
        return editor.cortar_video(video_path, output_path, start, end)
    except Exception as e:
        _reraise_processing(e)


def process_join(video_paths):
    """Orquesta la uni?n de videos e im?genes (im?genes como clips de duraci?n fija)."""
    try:
        ffmpeg_utils.ensure_ffmpeg_available()
        output_path = file_service.get_output_path()
        return editor.unir_videos(video_paths, output_path)
    except Exception as e:
        _reraise_processing(e)


def process_add_audio(video_path, audio_path):
    """Orquesta el agregado de audio."""
    try:
        ffmpeg_utils.ensure_ffmpeg_available()
        if file_service.is_image_path(video_path):
            raise ValueError("A?adir audio requiere un archivo de video, no una imagen.")
        output_path = file_service.get_output_path()
        return editor.agregar_audio(video_path, audio_path, output_path)
    except Exception as e:
        _reraise_processing(e)


def process_vertical(video_path):
    """Orquesta la conversi?n a vertical."""
    try:
        ffmpeg_utils.ensure_ffmpeg_available()
        if file_service.is_image_path(video_path):
            raise ValueError("La conversi?n vertical aplica a video. Usa la uni?n para im?genes.")
        output_path = file_service.get_output_path()
        return editor.convertir_vertical(video_path, output_path)
    except Exception as e:
        _reraise_processing(e)
