# Pedrozilla

Navegador de escritorio con interfaz propia sobre **Chromium (Qt WebEngine)** y
Python. Sin telemetría, sin cuentas y sin servicios en la nube: el historial,
los marcadores y los ajustes se quedan en tu equipo.

| Interfaz y tema Moderno | Nueva pestaña |
| --- | --- |
| ![Interfaz y tema Moderno de Pedrozilla](docs/screenshots/interfaz-modern.png) | ![Nueva pestaña de Pedrozilla](docs/screenshots/nueva-pestana.png) |

## Características

- Pestañas con grupos, fijado, silencio y vista dividida.
- Espacios de trabajo independientes (pestañas y grupos por espacio).
- Barra de direcciones con búsqueda, autocompletado y motores configurables.
- Historial, marcadores, descargas, modo lectura y Picture in Picture.
- Importación y exportación de marcadores en HTML (compatible con Firefox,
  Chrome y Edge) o JSON.
- Buscador rápido de pestañas abiertas y reapertura de pestañas cerradas.
- Autoguardado de sesión y restauración tras un cierre inesperado.
- Bloqueo básico de anuncios y rastreadores conocidos (lista propia ampliable).
- Apertura de enlaces `target="_blank"` y `window.open()` como pestañas nuevas,
  gestión de permisos y centro de privacidad.
- Arrastrar y soltar enlaces o archivos sobre la ventana para abrirlos.
- Opción para establecer Pedrozilla como navegador predeterminado (en Linux,
  mediante `xdg-settings`).
- Ventanas privadas, modo incógnito desde la línea de comandos y limpieza de datos.
- Temas claro, oscuro, clásico y moderno, con color de acento configurable.
- Página de nueva pestaña personalizable (reloj, buscador, accesos, notas).
- Extensiones de Chromium y actualizaciones comprobadas contra las releases de GitHub.
- Instaladores para Windows y paquetes `.deb` / `.tar.gz` para Linux.

## Requisitos

- Python **3.10 o superior** (para ejecutar desde el código).
- `PySide6 >= 6.6`, que incluye Qt WebEngine.
- En Linux, las bibliotecas habituales de Qt WebEngine (`libnss3`, `libxkbcommon`,
  `libasound2`, `libegl1`, etc.). Los paquetes publicados ya las necesitan solo
  en el sistema, no instalan Python.

## Instalación

### Linux

Descarga desde [Releases](https://github.com/ravesh1t/pedrozilla/releases) el
`.deb` o el `.tar.gz`:

```bash
# Debian / Ubuntu
sudo dpkg -i pedrozilla_<version>_amd64.deb

# Paquete portátil
tar -xzf Pedrozilla-<version>-linux-x86_64.tar.gz
cd Pedrozilla && ./install.sh
```

### Windows

Descarga `PedrozillaSetup-<version>.exe` (instalador sin permisos de
administrador) o el ZIP portátil, y ejecuta `Pedrozilla.exe`.

### Desde el código

```bash
git clone https://github.com/ravesh1t/pedrozilla.git
cd pedrozilla

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pedrozilla
```

También puedes instalarlo como paquete y lanzarlo con el comando `pedrozilla`:

```bash
pip install -e .
pedrozilla --help
```

Opciones de arranque:

```text
pedrozilla [--incognito] [--profile PERFIL] [--debug] [URL ...]
```

| Opción | Descripción |
| --- | --- |
| `--incognito`, `-i` | Abre una ventana privada. |
| `--profile PERFIL` | Abre con un perfil concreto (id o nombre). |
| `--debug` | Muestra los mensajes de la consola JavaScript. |

## Atajos

| Acción | Atajo |
| --- | --- |
| Nueva pestaña / ventana / ventana privada | `Ctrl+T` / `Ctrl+N` / `Ctrl+Shift+N` |
| Cerrar pestaña / reabrir pestaña cerrada | `Ctrl+W` / `Ctrl+Shift+T` |
| Barra de direcciones | `Ctrl+L` o `Alt+D` |
| Recargar / recargar sin caché | `Ctrl+R` o `F5` / `Ctrl+Shift+R` |
| Buscar en la página | `Ctrl+F` |
| Añadir marcador | `Ctrl+D` |
| Historial / descargas | `Ctrl+H` / `Ctrl+J` |
| Administrar marcadores / barra de marcadores | `Ctrl+Shift+O` / `Ctrl+Shift+B` |
| Buscar pestaña abierta | `Ctrl+Shift+A` |
| Ajustes / extensiones | `Ctrl+,` / `Ctrl+Shift+E` |
| Código fuente / DevTools | `Ctrl+U` / `Ctrl+Shift+I` |
| Modo lectura / pantalla completa | `F9` / `F11` |
| Vista dividida | `Alt+V` |
| Fijar / silenciar pestaña | `Alt+P` / `Alt+M` |
| Crear / gestionar grupos | `Alt+G` / `Alt+Shift+G` |
| Cambiar de espacio de trabajo | `Alt+W` |
| Pestaña 1–9 | `Ctrl+1` … `Ctrl+9` |
| Acerca de Pedrozilla | `F1` |

## Datos y privacidad

Pedrozilla no envía telemetría. Guarda los datos localmente:

- **Linux:** `~/.config/pedrozilla/` (`settings.json` compartido, `profiles.json`,
  `shortcuts.json`, historial y marcadores del perfil) y
  `~/.local/share/pedrozilla/` (caché y perfil de Chromium).
- **Windows:** `%APPDATA%\pedrozilla\` y `%LOCALAPPDATA%\pedrozilla\`.
- Los perfiles adicionales viven en `profiles/<id>/` dentro de esas mismas
  carpetas y se registran en `profiles.json`. Cada uno guarda su historial,
  marcadores, sesión, cookies y extensiones; los ajustes (`settings.json`) son
  comunes. El perfil «Personal» conserva las rutas históricas.

Puedes borrar esos directorios para restablecer el navegador por completo.

El bloqueo de rastreadores usa una lista integrada y se puede ampliar creando
`blocklist.txt` en la carpeta de configuración (un dominio por línea; las líneas
que empiezan por `#` son comentarios). El bloqueo solo afecta a subrecursos, no
a la navegación principal. Se puede desactivar en **Ajustes → Privacidad**.

## Desarrollo

```bash
# Tests (no necesitan pantalla; usan Qt en modo offscreen)
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v

# Lint
pip install ruff
ruff check pedrozilla tests pedrozilla_launcher.py
```

La versión vive en un único sitio: `pedrozilla/__init__.py` (`__version__`).
Los scripts de empaquetado y el workflow de release la leen de ahí, y el tag
`vX.Y.Z` debe coincidir con ese valor.

### Empaquetado

- **Windows:** `crear_exe.bat` genera `dist\Pedrozilla\`; `crear_setup.bat`
  crea el instalador NSIS a partir de esa carpeta.
- **Linux:** `./packaging/linux/build.sh` genera el `.tar.gz` y el `.deb` en
  `dist-linux/`. Requiere PyInstaller y `dpkg-deb`.
- **CI:** `.github/workflows/ci.yml` ejecuta los tests en cada push/PR y
  `.github/workflows/release.yml` publica los paquetes al subir un tag `v*`.

## Estructura

```text
pedrozilla/
├── pedrozilla/          # código de la aplicación
│   ├── browser.py       # ventana, pestañas, navegación y menús
│   ├── dialogs.py       # ajustes, historial, marcadores, privacidad…
│   ├── storage.py       # persistencia local (JSON)
│   ├── profiles.py      # registro de perfiles y arranque con --profile
│   ├── internal_pages.py # ajustes, perfiles y tienda como páginas locales
│   ├── internal_bridge.py # puente QWebChannel de las páginas internas
│   ├── store.py         # catálogo y descarga de extensiones open source
│   ├── newtab*.py       # página de nueva pestaña (HTML + puente Qt/JS)
│   ├── downloads.py     # gestor de descargas
│   ├── blocker.py       # bloqueo básico de anuncios y rastreadores
│   ├── extensions.py    # extensiones de Chromium
│   ├── reader.py        # modo lectura y PiP
│   ├── theme.py         # temas y estilos
│   └── updates.py       # comprobación de actualizaciones
├── tests/               # pruebas con unittest
├── installer/           # instalador NSIS (Windows)
├── packaging/linux/     # empaquetado Linux
└── docs/                # capturas
```

## Colaboración

Pedrozilla funciona en **[LucaX OS](https://github.com/LucaMac586/LucaX-OS)**. Gracias al proyecto LucaX OS por la colaboración y compatibilidad.

## Licencia

[MIT](LICENSE) © 2026 Pedrozilla.
