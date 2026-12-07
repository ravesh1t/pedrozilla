# Changelog

Todas las versiones relevantes de Pedrozilla. La versión se define únicamente
en `pedrozilla/__init__.py` y los tags siguen el formato `vX.Y.Z`.

## 1.2.0 — 2026-12-07

Esta versión se centra en privacidad, rapidez de uso diario y en hacer que la
página de nueva pestaña sea realmente funcional.

### Privacidad y rendimiento

- Bloqueo básico de rastreadores y anuncios conocidos, activado por defecto e
  interceptando solo subrecursos (no rompe la navegación principal).
- Lista de bloqueo ampliable con `blocklist.txt` en la carpeta de configuración.
- Ajustes de privacidad aplicados de verdad al motor: DNS prefetch, auditoría
  de enlaces (ping), geolocalización por HTTP y acceso de archivos locales a la red.
- Caché del perfil persistente limitada a 200 MB; perfiles privados sin persistencia.
- Sin telemetría ni cuentas. La única conexión opcional es la comprobación de
  actualizaciones contra GitHub Releases.

### Sesión y uso diario

- Autoguardado de sesión cada 15 segundos.
- Restauración de la sesión anterior tras un cierre inesperado, con confirmación.
- Pestañas cerradas persistentes entre reinicios (hasta 20).
- Buscador de pestañas abiertas con `Ctrl+Shift+A`.
- Importación y exportación de marcadores en HTML (Firefox/Chrome/Edge) y JSON.
- Arrastrar y soltar enlaces o archivos sobre la ventana para abrirlos.
- Acción para establecer Pedrozilla como navegador predeterminado en Linux.

### Interfaz

- Menú principal más alto (aprovecha casi toda la pantalla hacia abajo).
- Scroll del menú oculto visualmente pero funcional con rueda, trackpad y teclado.
- Página de nueva pestaña funcional:
  - búsqueda web real al pulsar Enter;
  - notas, recordatorios, enlaces y secciones guardados en el perfil;
  - botones de historial, ajustes y espacios conectados al navegador;
  - selector de espacios que abre el gestor real.
- Centro de privacidad: el cambio de JavaScript se aplica al momento.

### Actualizaciones

- Comprobación manual desde **Ayuda → Buscar actualizaciones**.
- Comprobación automática silenciosa una vez cada 24 horas (si está activada).
- Solo avisa de la nueva versión; no descarga ni instala nada.
- El intento se registra tras cada comprobación para no repetir consultas en bucle
  cuando no hay red.

### Documentación y proyecto

- README reescrito en español.
- `docs/QUE_ES_PEDROZILLA.md`: descripción básica del navegador.
- `docs/ESTADO.md`: estado actual y hoja de ruta priorizada.
- Mención de la colaboración y compatibilidad con
  [LucaX OS](https://github.com/LucaMac586/LucaX-OS).
- CI con lint, wheel y tests; release automatizada con validación de versión/tag.
- La versión vive en un único lugar: `pedrozilla/__init__.py`.

## 1.1.3 — 2026-11-24

- Base Chromium (Qt WebEngine) con instaladores para Windows y Linux.
- Pestañas, grupos, espacios de trabajo, marcadores, historial y descargas.
- Ventanas privadas, permisos por sitio, temas y extensiones Chromium (MV3).
- Página de nueva pestaña y comprobación de actualizaciones.
