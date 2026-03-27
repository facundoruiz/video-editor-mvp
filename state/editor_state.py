import reflex as rx
import os
import asyncio
from services import file_service, video_service
from utils.logger import get_logger

logger = get_logger("state.editor_state")

class EditorState(rx.State):
    """Estado global del editor de video."""
    
    # Rutas de archivos
    video_path: str = ""
    audio_path: str = ""
    output_path: str = ""
    video_list: list[str] = []
    
    # UI state
    processing: bool = False
    status: str = "Esperando archivos..."
    start_time: float = 0.0
    end_time: float = 10.0
    
    # Nombre de archivos para visualización
    video_filename: str = ""
    audio_filename: str = ""
    video_count: int = 0

    async def handle_video_upload(self, files: list[rx.UploadFile]):
        """Maneja la subida de uno o varios archivos de video o imagen."""
        self.video_list = []
        for file in files:
            if not file_service.validate_media_upload(file.filename):
                logger.warning("Archivo ignorado (no es video/imagen aceptado): %s", file.filename)
                continue
            upload_data = await file.read()
            path = file_service.save_upload(upload_data, file.filename)
            self.video_list.append(path)

        if self.video_list:
            self.video_path = self.video_list[0]
            self.video_filename = os.path.basename(self.video_path)
            self.video_count = len(self.video_list)
            self.status = f"{self.video_count} archivo(s) de media cargados."
            logger.info(f"Media cargados: {self.video_list}")

    async def handle_audio_upload(self, files: list[rx.UploadFile]):
        """Maneja la subida de archivos de audio."""
        for file in files:
            upload_data = await file.read()
            self.audio_path = file_service.save_upload(upload_data, file.filename)
            self.audio_filename = file.filename
            self.status = f"Audio cargado: {file.filename}"
            logger.info(f"Audio cargado: {self.audio_path}")

    def set_start_time(self, val):
        try:
            self.start_time = float(val) if val not in (None, "") else 0.0
        except (TypeError, ValueError):
            self.start_time = 0.0

    def set_end_time(self, val):
        try:
            self.end_time = float(val) if val not in (None, "") else 10.0
        except (TypeError, ValueError):
            self.end_time = 10.0

    @rx.event(background=True)
    async def procesar_corte(self):
        """Ejecuta el corte de video en segundo plano."""
        async with self:
            if not self.video_path and self.video_list:
                self.video_path = self.video_list[0]
            if not self.video_path:
                self.status = "Error: Carga un video primero."
                return
            self.processing = True
            self.status = "Cortando video..."
        
        try:
            # Ejecutar en thread pool para no bloquear el event loop
            loop = asyncio.get_event_loop()
            result_path = await loop.run_in_executor(
                None, 
                video_service.process_cut, 
                self.video_path, self.start_time, self.end_time
            )
            
            async with self:
                self.output_path = result_path
                self.status = "Corte completado exitosamente."
        except Exception as e:
            async with self:
                self.status = f"Error al cortar: {str(e)}"
        finally:
            async with self:
                self.processing = False

    @rx.event(background=True)
    async def procesar_audio(self):
        """Agrega audio al video."""
        async with self:
            if not self.video_path and self.video_list:
                self.video_path = self.video_list[0]
            if not self.video_path or not self.audio_path:
                self.status = "Error: Carga video y audio primero."
                return
            self.processing = True
            self.status = "Agregando audio..."
        
        try:
            loop = asyncio.get_event_loop()
            result_path = await loop.run_in_executor(
                None, 
                video_service.process_add_audio, 
                self.video_path, self.audio_path
            )
            
            async with self:
                self.output_path = result_path
                self.status = "Audio agregado exitosamente."
        except Exception as e:
            async with self:
                self.status = f"Error al agregar audio: {str(e)}"
        finally:
            async with self:
                self.processing = False

    @rx.event(background=True)
    async def procesar_vertical(self):
        """Convierte video a vertical."""
        async with self:
            if not self.video_path and self.video_list:
                self.video_path = self.video_list[0]
            if not self.video_path:
                self.status = "Error: Carga un video primero."
                return
            self.processing = True
            self.status = "Convirtiendo a vertical..."
        
        try:
            loop = asyncio.get_event_loop()
            result_path = await loop.run_in_executor(
                None, 
                video_service.process_vertical, 
                self.video_path
            )
            
            async with self:
                self.output_path = result_path
                self.status = "Conversión vertical completada."
        except Exception as e:
            async with self:
                self.status = f"Error en conversión vertical: {str(e)}"
        finally:
            async with self:
                self.processing = False

    @rx.event(background=True)
    async def procesar_union(self):
        """Une los videos cargados."""
        async with self:
            if len(self.video_list) < 2:
                self.status = "Error: Carga al menos 2 archivos (video o imagen) para unir."
                return
            self.processing = True
            self.status = f"Uniendo {len(self.video_list)} videos..."
        
        try:
            loop = asyncio.get_event_loop()
            result_path = await loop.run_in_executor(
                None, 
                video_service.process_join, 
                self.video_list
            )
            
            async with self:
                self.output_path = result_path
                self.status = "Unión completada exitosamente."
        except Exception as e:
            async with self:
                self.status = f"Error al unir: {str(e)}"
        finally:
            async with self:
                self.processing = False

    def clear_state(self):
        """Limpia el estado actual."""
        self.video_path = ""
        self.audio_path = ""
        self.output_path = ""
        self.video_filename = ""
        self.audio_filename = ""
        self.video_list = []
        self.video_count = 0
        self.status = "Esperando archivos..."

    @rx.var
    def output_url(self) -> str:
        """Genera la URL para el preview del video de salida."""
        if not self.output_path:
            return ""
        return self._to_asset_url(self.output_path)

    @rx.var
    def input_url(self) -> str:
        """URL del archivo principal cargado para preview en UI."""
        if not self.video_path:
            return ""
        return self._to_asset_url(self.video_path)

    @rx.var
    def primary_is_video(self) -> bool:
        """True si el primer archivo cargado es video (no solo imagen)."""
        if not self.video_path:
            return False
        return file_service.is_video_path(self.video_path)

    @staticmethod
    def _to_asset_url(path: str) -> str:
        """
        Convierte una ruta local a URL pública servida por Reflex.
        Soporta rutas relativas (assets/input/...) y absolutas.
        """
        normalized = path.replace("\\", "/")
        marker = "assets/"
        if marker in normalized:
            return "/" + normalized.split(marker, 1)[1]
        return "/" + normalized.lstrip("/")
