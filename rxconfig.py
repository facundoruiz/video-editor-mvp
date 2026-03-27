import reflex as rx
from reflex.plugins.sitemap import SitemapPlugin

# Reflex resuelve por defecto `app_name.app_name` (p. ej. app.app = paquete app/).
# Con `app.py` en la raíz, hay que fijar el import del módulo explícitamente.
config = rx.Config(
    app_name="app",
    app_module_import="app",
    disable_plugins=[SitemapPlugin],
)
