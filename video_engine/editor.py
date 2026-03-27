try:
    from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips
except ImportError:
    # MoviePy v2.x compatible imports
    from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips
try:
    from moviepy.editor import ImageClip
except ImportError:
    from moviepy import ImageClip
import os
from utils.logger import get_logger

logger = get_logger("video_engine.editor")

# Extensiones tratadas como imagen estática (clip de duración fija al unir)
_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
_IMAGE_CLIP_DURATION = 5.0
_IMAGE_CLIP_FPS = 24

def _get_subclip(clip, start, end):
    if hasattr(clip, "subclipped"):
        return clip.subclipped(start, end)
    return clip.subclip(start, end)

def _set_audio(clip, audio):
    if hasattr(clip, "with_audio"):
        return clip.with_audio(audio)
    return clip.set_audio(audio)

def _crop(clip, **kwargs):
    if hasattr(clip, "cropped"):
        return clip.cropped(**kwargs)
    return clip.crop(**kwargs)

def _resize(clip, **kwargs):
    if hasattr(clip, "resized"):
        return clip.resized(**kwargs)
    return clip.resize(**kwargs)


def _is_image_path(path: str) -> bool:
    return os.path.splitext(path)[1].lower() in _IMAGE_EXTS


def _clip_from_image(path: str):
    """Convierte una imagen en un clip de video de duración fija (para concatenar)."""
    clip = ImageClip(path)
    if hasattr(clip, "with_duration"):
        clip = clip.with_duration(_IMAGE_CLIP_DURATION)
        clip = clip.with_fps(_IMAGE_CLIP_FPS)
    else:
        clip = clip.set_duration(_IMAGE_CLIP_DURATION).set_fps(_IMAGE_CLIP_FPS)
    return clip


def _clip_from_media_path(path: str):
    """Abre un VideoFileClip o un ImageClip según la extensión."""
    if _is_image_path(path):
        return _clip_from_image(path)
    return VideoFileClip(path)


def get_video_duration(path: str) -> float:
    """Duración en segundos; solo para archivos de video."""
    if _is_image_path(path):
        raise ValueError("No es un archivo de video.")
    with VideoFileClip(path) as clip:
        return float(clip.duration)


def cortar_video(input_path, output_path, start, end):
    """Corta un video desde start hasta end segundos."""
    try:
        logger.info(f"Cortando video {input_path} desde {start} hasta {end}")
        with VideoFileClip(input_path) as clip:
            # Asegurar que el tiempo de fin no exceda la duración
            end_time = min(end, clip.duration)
            if start >= end_time:
                raise ValueError("El tiempo de inicio debe ser menor que el tiempo de fin.")
            
            new_clip = _get_subclip(clip, start, end_time)
            new_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        return output_path
    except Exception as e:
        logger.error(f"Error cortando video: {e}")
        raise e

def unir_videos(lista_videos, output_path):
    """Une una lista de rutas de videos e imágenes en un solo archivo."""
    logger.info(f"Uniendo {len(lista_videos)} archivos de media")
    clips = []
    final_clip = None
    try:
        for p in lista_videos:
            clips.append(_clip_from_media_path(p))
        final_clip = concatenate_videoclips(clips, method="compose")
        final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        return output_path
    except Exception as e:
        logger.error(f"Error uniendo videos: {e}")
        raise e
    finally:
        if final_clip is not None:
            try:
                final_clip.close()
            except Exception:
                pass
        for clip in clips:
            try:
                clip.close()
            except Exception:
                pass

def agregar_audio(video_path, audio_path, output_path):
    """Agrega un archivo de audio a un video."""
    try:
        logger.info(f"Agregando audio {audio_path} a {video_path}")
        with VideoFileClip(video_path) as video_clip:
            with AudioFileClip(audio_path) as audio_clip:
                # Si el audio es más largo que el video, se corta
                if audio_clip.duration > video_clip.duration:
                    audio_clip = _get_subclip(audio_clip, 0, video_clip.duration)
                
                final_video = _set_audio(video_clip, audio_clip)
                final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")
        return output_path
    except Exception as e:
        logger.error(f"Error agregando audio: {e}")
        raise e

def convertir_vertical(input_path, output_path):
    """Convierte un video a formato vertical (9:16) con relleno o recorte."""
    try:
        logger.info(f"Convirtiendo a vertical: {input_path}")
        with VideoFileClip(input_path) as clip:
            # Ratio 9:16
            target_ratio = 9/16
            current_ratio = clip.w / clip.h
            
            if current_ratio > target_ratio:
                # El video es más ancho de lo necesario, recortar laterales
                new_width = int(clip.h * target_ratio)
                x_center = clip.w / 2
                final_clip = _crop(clip, x1=x_center - new_width/2, y1=0, x2=x_center + new_width/2, y2=clip.h)
            else:
                # El video es más alto de lo necesario (raro) o ya es vertical
                # Simplemente redimensionar si es necesario
                final_clip = _resize(clip, height=1920) if clip.h != 1920 else clip
            
            final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        return output_path
    except Exception as e:
        logger.error(f"Error convirtiendo a vertical: {e}")
        raise e
