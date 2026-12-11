# Changelog

Todas las versiones relevantes de Pedrozilla. La versión se define únicamente
en `pedrozilla/__init__.py` y los tags siguen el formato `vX.Y.Z`.

## 1.3.0 — 2026-12-11

Esta versión añade perfiles reales, páginas internas en pestañas y una tienda
local de extensiones open source.

### Páginas internas

- **Ajustes, perfiles y extensiones viven en pestañas**, como en Firefox:
  `pedrozilla://settings`, `pedrozilla://profiles` y `pedrozilla://extensions`
  (también se aceptan `chrome://settings`, `about:ajustes`, etc.).
- Las páginas se generan con el tema y el color de acento activos y hablan con
  el navegador mediante un puente local `QWebChannel`; no necesitan conexión.
- Recargar, el menú contextual y la sesión respetan las URLs internas.

### Perfiles

- Registro compartido `profiles.json` con perfil predeterminado, fechas de
  creación/uso y nombre editable.
- Cada perfil tiene sus propios datos de navegación (historial, marcadores,
  sesión, cookies, caché y extensiones). Los ajustes —tema, acento, buscador,
  privacidad— son comunes para que se conserven al cambiar de perfil o
  reiniciar. «Personal» conserva las rutas históricas.
- Nueva opción de arranque `--profile PERFIL` (por id o nombre).
- Abrir otro perfil lanza una instancia nueva del navegador para no mezclar
  datos de Chromium en caliente.
- Gestor visual para crear, renombrar, borrar y elegir el perfil de arranque.

### Tienda local de extensiones

- Catálogo curado de proyectos open source (uBlock Origin Lite, Dark Reader,
  SponsorBlock, KeePassXC-Browser, Stylus, Violentmonkey, Bitwarden, etc.).
- Descarga la última release de GitHub, elige el ZIP de Chromium y valida que el
  `manifest.json` esté en la raíz y sea Manifest V3 antes de instalar.
- Instalación, activación, desactivación y desinstalación desde la página, con
  progreso de descarga y URL de reserva si la API de GitHub no responde.
- Instalación manual de un `.zip` o de una carpeta, y acceso a la carpeta de
  extensiones del perfil.

### Correcciones

- Los ajustes (tema, acento, buscador, privacidad, etc.) se guardan una sola vez
  en la configuración raíz compartida: se conservan al cambiar de perfil y al
  cerrar y volver a abrir el navegador. Cada escritura relee el archivo para no
  pisar cambios hechos desde otra ventana o instancia.
- El logotipo oficial sustituye a la letra «P» en la barra lateral de las
  páginas internas y en el avatar de la nueva pestaña, que ahora va sin borde y
  algo más grande.
- La tienda ya instala las extensiones: la descarga correcta se confundía con
  un error porque los estados de red de Qt son siempre verdaderos (incluido
  «sin error») y hay que compararlos explícitamente.
- **Inicio de sesión en Google**: el navegador deja de hacerse pasar por Chrome
  y anuncia el UA real del motor (`QtWebEngine`), que Google sí admite. Antes
  mostraba «This browser or app may not be secure».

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
