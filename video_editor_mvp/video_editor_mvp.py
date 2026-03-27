import reflex as rx
from state.editor_state import EditorState

def header():
    return rx.vstack(
        rx.heading("🎬 MoviePy MVP Video Editor", size="8", margin_bottom="4"),
        rx.text("Edita tus videos de forma sencilla y rápida", color_scheme="gray"),
        width="100%",
        align_items="center",
        padding_y="6",
        background_color="var(--accent-2)",
        border_radius="lg",
        margin_bottom="8",
    )

def upload_section():
    return rx.vstack(
        rx.heading("1. Cargar Archivos", size="4"),
        rx.hstack(
            rx.vstack(
                rx.text("Video o imagen (varios para unir; imágenes = 5s cada una)"),
                rx.upload(
                    rx.vstack(
                        rx.button("Seleccionar archivos", color_scheme="blue", variant="surface"),
                        rx.text("Puedes subir varios para unir"),
                    ),
                    id="upload_video",
                    multiple=True,
                    accept={
                        "video/*": [".mp4", ".mov", ".avi", ".mkv", ".webm"],
                        "image/*": [".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"],
                    },
                    border="1px dashed var(--accent-8)",
                    padding="4",
                    on_drop=EditorState.handle_video_upload(rx.upload_files(upload_id="upload_video")),
                ),
                rx.cond(
                    EditorState.video_count > 0,
                    rx.text(f"✅ {EditorState.video_count} archivo(s) listos", color_scheme="green"),
                ),
                align_items="start",
            ),
            rx.vstack(
                rx.text("Audio (MP3, WAV...)"),
                rx.upload(
                    rx.vstack(
                        rx.button("Seleccionar Audio", color_scheme="blue", variant="surface"),
                        rx.text("O arrastra y suelta aquí"),
                    ),
                    id="upload_audio",
                    multiple=False,
                    accept={
                        "audio/*": [".mp3", ".wav", ".aac"]
                    },
                    border="1px dashed var(--accent-8)",
                    padding="4",
                    on_drop=EditorState.handle_audio_upload(rx.upload_files(upload_id="upload_audio")),
                ),
                rx.cond(
                    EditorState.audio_filename,
                    rx.text(f"✅ {EditorState.audio_filename}", color_scheme="green"),
                ),
                align_items="start",
            ),
            spacing="8",
            width="100%",
        ),
        width="100%",
        padding="6",
        background_color="var(--gray-2)",
        border_radius="lg",
    )

def tools_section():
    return rx.vstack(
        rx.heading("2. Herramientas de Edición", size="4"),
        rx.hstack(
            # Corte
            rx.vstack(
                rx.text("Corte de Video (segundos)"),
                rx.hstack(
                    rx.vstack(
                        rx.text("Inicio", size="1"),
                        rx.input(placeholder="0.0", on_change=EditorState.set_start_time, width="80px"),
                    ),
                    rx.vstack(
                        rx.text("Fin", size="1"),
                        rx.input(placeholder="10.0", on_change=EditorState.set_end_time, width="80px"),
                    ),
                ),
                rx.button(
                    "Cortar Video", 
                    on_click=EditorState.procesar_corte,
                    loading=EditorState.processing,
                    disabled=EditorState.processing | ~EditorState.video_path | ~EditorState.primary_is_video,
                    color_scheme="orange",
                ),
                align_items="start",
                padding="4",
                border="1px solid var(--gray-4)",
                border_radius="md",
            ),
            # Audio
            rx.vstack(
                rx.text("Audio & Mezcla"),
                rx.button(
                    "Agregar Audio", 
                    on_click=EditorState.procesar_audio,
                    loading=EditorState.processing,
                    disabled=EditorState.processing | ~EditorState.video_path | ~EditorState.audio_path | ~EditorState.primary_is_video,
                    color_scheme="purple",
                ),
                align_items="start",
                padding="4",
                border="1px solid var(--gray-4)",
                border_radius="md",
                height="100%",
                justify_content="center",
            ),
            # Vertical
            rx.vstack(
                rx.text("Formato RRSS"),
                rx.button(
                    "Convertir a 9:16", 
                    on_click=EditorState.procesar_vertical,
                    loading=EditorState.processing,
                    disabled=EditorState.processing | ~EditorState.video_path | ~EditorState.primary_is_video,
                    color_scheme="pink",
                ),
                align_items="start",
                padding="4",
                border="1px solid var(--gray-4)",
                border_radius="md",
                height="100%",
                justify_content="center",
            ),
            # Union
            rx.vstack(
                rx.text("Combinar clips"),
                rx.button(
                    "Unir videos/imágenes", 
                    on_click=EditorState.procesar_union,
                    loading=EditorState.processing,
                    disabled=EditorState.processing | (EditorState.video_count < 2),
                    color_scheme="cyan",
                ),
                align_items="start",
                padding="4",
                border="1px solid var(--gray-4)",
                border_radius="md",
                height="100%",
                justify_content="center",
            ),
            spacing="4",
            width="100%",
        ),
        width="100%",
        padding="6",
        background_color="var(--gray-2)",
        border_radius="lg",
    )

def status_section():
    return rx.vstack(
        rx.heading("3. Estado y Preview", size="4"),
        rx.text(EditorState.status, font_weight="bold"),
        rx.cond(
            EditorState.processing,
            rx.progress(is_indeterminate=True, width="100%"),
        ),
        rx.cond(
            EditorState.primary_is_video,
            rx.vstack(
                rx.text("Preview del Video Cargado:"),
                rx.video(
                    src=EditorState.input_url,
                    width="100%",
                    height="auto",
                    controls=True,
                ),
                width="100%",
                align_items="center",
            ),
        ),
        rx.cond(
            EditorState.output_url,
            rx.vstack(
                rx.text("Preview del Resultado:"),
                rx.video(
                    src=EditorState.output_url,
                    width="100%",
                    height="auto",
                    controls=True,
                ),
                rx.link(
                    rx.button("Descargar Video", color_scheme="green"),
                    href=EditorState.output_url,
                    download="output.mp4",
                ),
                align_items="center",
                width="100%",
            ),
        ),
        width="100%",
        padding="6",
        background_color="var(--gray-2)",
        border_radius="lg",
    )

def index() -> rx.Component:
    return rx.container(
        header(),
        rx.vstack(
            upload_section(),
            tools_section(),
            status_section(),
            rx.button("Limpiar Todo", on_click=EditorState.clear_state, variant="ghost", color_scheme="red"),
            spacing="8",
            padding_bottom="10",
        ),
        size="3",
    )

app = rx.App(
    theme=rx.theme(
        appearance="light",
        has_background=True,
        accent_color="blue",
    )
)
app.add_page(index, title="MoviePy Video Editor MVP")
