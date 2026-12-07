# Estado de Pedrozilla

Documento vivo con lo implementado y lo que falta para que Pedrozilla sea un navegador ligero, privado y usable a diario.

## Lo nuevo (esta tanda)

### Rendimiento y privacidad
- **Bloqueo básico de rastreadores** activado por defecto (`pedrozilla/blocker.py`): intercepta subrecursos conocidos (publicidad/analítica) sin tocar la navegación principal. La lista se puede ampliar con `blocklist.txt` en la carpeta de configuración (un dominio por línea).
- **Ajustes de privacidad reales**: DNS prefetch, auditoría de enlaces (ping), geolocalización en HTTP y acceso de archivos locales a la red ahora se aplican al motor (antes solo se guardaban).
- **Sin telemetría**: no hay cuentas ni servicios propios; la única conexión opcional es la comprobación de actualizaciones contra GitHub Releases.
- **Caché limitada** del perfil persistente (200 MB) y perfiles privados sin persistencia.

### Sesión y uso diario
- **Autoguardado de sesión** cada 15 s y restauración tras cierre inesperado (pregunta al arrancar).
- **Pestañas cerradas** guardadas entre reinicios (hasta 20).
- **Buscador de pestañas** (`Ctrl+Shift+A`) por título o URL.
- **Importar/exportar marcadores** en HTML (compatible con Firefox/Chrome/Edge) y JSON.
- **Arrastrar y soltar** enlaces/archivos sobre la ventana para abrirlos.
- **“Establecer como navegador predeterminado”** (Linux, `xdg-settings`).

### Interfaz
- **Menú principal más alto**: aprovecha casi toda la pantalla hacia abajo; la barra de scroll se oculta pero el desplazamiento con rueda/teclado sigue funcionando.
- **Página de nueva pestaña funcional**: búsqueda web real (Enter), notas/recordatorios/enlaces/secciones con guardado en el perfil, botones de historial y ajustes conectados al navegador, y selector de espacios que abre el gestor real.
- **Centro de privacidad**: el cambio de JavaScript se aplica al momento (recarga pestañas).

### Actualizaciones
- Comprobación manual: **Ayuda → Buscar actualizaciones**.
- Comprobación automática silenciosa: una vez cada 24 h (si está activada en Ajustes → General), consultando la última release de GitHub. Solo avisa; no descarga ni instala nada.

## Ya existía antes
- Pestañas, grupos, fijado, silencio, vista dividida.
- Espacios de trabajo.
- Historial, marcadores, descargas, modo lectura, Picture in Picture.
- Ventanas privadas/incógnito.
- Permisos por sitio, limpieza de datos, gestor de certificados básico.
- Extensiones Chromium (MV3) en perfiles normales.
- Temas claro/oscuro/clásico/moderno.

## Por venir (prioridad sugerida)

### Prioridad alta
- [ ] **Sugerencias de búsqueda online** (opcional, desactivable) en la omnibox.
- [ ] **Restauración de sesión multi-ventana** completa.
- [ ] **Bloqueador más completo**: listas opcionales (EasyList/uBO lite) importables por URL/archivo, con contador por página.
- [ ] **Gestor de descargas** con historial persistente y “abrir al terminar”.
- [ ] **Buscador dentro de ajustes/historial** más visible y rápido.

### Prioridad media
- [ ] **Gestor de contraseñas** local (con cifrado del sistema) / integración con secretos del escritorio.
- [ ] **Notificaciones web nativas** (presentador de notificaciones).
- [ ] **Perfiles separados** (además de normal/privado).
- [ ] **Importar/exportar** historial y configuración completa.
- [ ] **Captura de pantalla** de página completa.
- [ ] **Traducción** (servicio configurable, opcional).

### Prioridad baja / investigación
- [ ] **Sincronización opcional** (fuera de alcance por ahora: requiere backend).
- [ ] **Aislamiento por sitio** avanzado según capacidades de QtWebEngine.
- [ ] **Lector RSS** simple.
- [ ] **PWA/instalar sitio** (según soporte QtWebEngine).

## Cómo probar rápido

```bash
cd pedrozilla-main
QT_QPA_PLATFORM=offscreen .venv/bin/python -m unittest discover -s tests -v
.venv/bin/ruff check .
~/.local/bin/pedrozilla
```

## Notas
- La versión se define solo en `pedrozilla/__init__.py`.
- El bloqueo de rastreadores es deliberadamente conservador para evitar romper páginas.
