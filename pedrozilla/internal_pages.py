"""Páginas internas de Pedrozilla: ajustes, perfiles y tienda de extensiones.

Se generan como HTML con los tokens del tema y se cargan en una pestaña real
del navegador (``pedrozilla://settings``, ``pedrozilla://profiles`` y
``pedrozilla://extensions``). No necesitan conexión: el CSS y el cliente de
QWebChannel van embebidos, y los datos llegan del perfil local a través del
puente de Python (ver ``internal_bridge.py``).
"""

from __future__ import annotations

import html
import json
from typing import Any

from .branding import logo_data_uri
from .storage import SEARCH_ENGINES
from .tokens import DEFAULT_ACCENT, css_vars
from .webchannel import QWEBCHANNEL_JS

PAGE_URLS = {
    "settings": "pedrozilla://settings",
    "profiles": "pedrozilla://profiles",
    "extensions": "pedrozilla://extensions",
}

PAGE_TITLES = {
    "settings": "Ajustes",
    "profiles": "Perfiles",
    "extensions": "Extensiones",
}


def kind_for_url(text: str) -> str | None:
    """Devuelve la página interna a la que apunta una URL, si la hay."""
    value = (text or "").strip().lower()
    for prefix in ("pedrozilla://", "chrome://", "chromium://", "about:"):
        if value.startswith(prefix):
            page = value[len(prefix):].strip("/").split("/")[0]
            aliases = {
                "settings": "settings",
                "preferences": "settings",
                "ajustes": "settings",
                "profiles": "profiles",
                "perfiles": "profiles",
                "extensions": "extensions",
                "extensiones": "extensions",
                "tienda": "extensions",
                "store": "extensions",
            }
            return aliases.get(page)
    return None


_NAV_ICONS = {
    "settings": (
        '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3'
        'M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>'
    ),
    "profiles": (
        '<circle cx="9" cy="8" r="3.5"/><path d="M3.5 20a5.5 5.5 0 0 1 11 0"/>'
        '<circle cx="17.5" cy="9.5" r="2.5"/><path d="M15.5 20a4.5 4.5 0 0 1 5.5-4.4"/>'
    ),
    "extensions": (
        '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/>'
        '<rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>'
    ),
    "home": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
    "palette": (
        '<path d="M12 3a9 9 0 1 0 0 18h1.5a2.5 2.5 0 0 0 0-5H12a2 2 0 0 1 0-4h3.5'
        'A5.5 5.5 0 0 0 21 6.5C19 4.4 15.8 3 12 3z"/><circle cx="7.5" cy="9" r="1"/>'
        '<circle cx="10" cy="6.5" r="1"/><circle cx="14" cy="6.5" r="1"/>'
    ),
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M16 16l4 4"/>',
    "privacy": (
        '<path d="M12 3l7 3v5c0 4.5-3 7.5-7 10-4-2.5-7-5.5-7-10V6z"/>'
        '<path d="M9 12l2 2 4-4"/>'
    ),
    "download": '<path d="M12 4v11m-4-4l4 4 4-4M5 20h14"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "trash": '<path d="M5 7h14M9 7V4h6v3M7 7l1 13h8l1-13"/>',
    "refresh": '<path d="M20 12a8 8 0 1 1-2.4-5.7M20 4v5h-5"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9"/><path d="M19 14v5H5V5h5"/>',
}

_NAV = (
    ("settings", "Ajustes", "Preferencias del navegador"),
    ("profiles", "Perfiles", "Identidades y datos separados"),
    ("extensions", "Extensiones", "Tienda local de código abierto"),
)


def _icon(name: str, size: int = 18) -> str:
    body = _NAV_ICONS.get(name, _NAV_ICONS["info"])
    return (
        f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="1.75" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    )


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def _esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""))


def _nav_html(active: str) -> str:
    links = []
    for key, label, hint in _NAV:
        current = " active" if key == active else ""
        links.append(
            f'<button class="navlink{current}" data-nav="{key}" title="{_esc(hint)}">'
            f"{_icon(key)}<span>{_esc(label)}</span></button>"
        )
    links.append(
        '<button class="navlink" data-nav="newtab" title="Abrir la página de nueva pestaña">'
        f"{_icon('home')}<span>Nueva pestaña</span></button>"
    )
    return "".join(links)


# ---------------------------------------------------------------------------
# Esquema de ajustes
# ---------------------------------------------------------------------------

def settings_schema() -> list[dict[str, Any]]:
    """Secciones y controles de la página de ajustes."""
    engines = [(key, value[0]) for key, value in SEARCH_ENGINES.items()]
    return [
        {
            "id": "general",
            "title": "General",
            "desc": "Inicio, arranque y actualizaciones.",
            "icon": "home",
            "fields": [
                {
                    "key": "homepage",
                    "type": "text",
                    "label": "Página de inicio",
                    "placeholder": "https://ejemplo.com",
                    "hint": "Si lo dejas vacío se abre la página de nueva pestaña.",
                },
                {
                    "key": "startup",
                    "type": "select",
                    "label": "Al abrir Pedrozilla",
                    "options": [
                        ("newtab", "Mostrar la página de nueva pestaña"),
                        ("restore", "Restaurar las pestañas de la última sesión"),
                        ("homepage", "Abrir la página de inicio"),
                    ],
                },
                {
                    "key": "check_updates",
                    "type": "bool",
                    "label": "Buscar actualizaciones automáticamente",
                    "hint": "Consulta GitHub Releases como máximo una vez al día.",
                },
            ],
        },
        {
            "id": "appearance",
            "title": "Apariencia",
            "desc": "Tema, color de acento y lectura.",
            "icon": "palette",
            "fields": [
                {
                    "key": "theme",
                    "type": "select",
                    "label": "Tema de la interfaz",
                    "options": [
                        ("modern", "Moderno (Pedrozilla Modern)"),
                        ("light", "Claro"),
                        ("dark", "Oscuro"),
                        ("classic", "Clásico (Firefox 7)"),
                    ],
                },
                {
                    "key": "accent",
                    "type": "color",
                    "label": "Color de acento",
                    "hint": "Se aplica a la interfaz y a la página de inicio.",
                },
                {
                    "key": "show_bookmarks_bar",
                    "type": "bool",
                    "label": "Mostrar la barra de marcadores",
                },
                {
                    "key": "default_zoom",
                    "type": "number",
                    "label": "Zoom predeterminado",
                    "suffix": "%",
                    "scale": 100,
                    "min": 25,
                    "max": 500,
                    "step": 5,
                },
                {
                    "key": "reader_font_size",
                    "type": "number",
                    "label": "Tamaño de letra del modo lectura",
                    "suffix": "px",
                    "min": 12,
                    "max": 36,
                },
                {
                    "key": "reader_width",
                    "type": "number",
                    "label": "Ancho del texto del modo lectura",
                    "suffix": "px",
                    "min": 480,
                    "max": 1400,
                    "step": 20,
                },
            ],
        },
        {
            "id": "search",
            "title": "Búsqueda",
            "desc": "Motor usado por la barra de direcciones.",
            "icon": "search",
            "fields": [
                {
                    "key": "search_engine",
                    "type": "select",
                    "label": "Motor de búsqueda",
                    "options": engines,
                    "hint": "También puedes cambiarlo desde el buscador de la nueva pestaña.",
                }
            ],
        },
        {
            "id": "privacy",
            "title": "Privacidad y seguridad",
            "desc": "Controles que se aplican al motor Chromium.",
            "icon": "privacy",
            "fields": [
                {
                    "key": "javascript",
                    "type": "bool",
                    "label": "Permitir JavaScript",
                    "hint": "Desactivarlo rompe la mayoría de sitios y también estas páginas internas.",
                },
                {
                    "key": "block_trackers",
                    "type": "bool",
                    "label": "Bloquear anuncios y rastreadores conocidos",
                    "hint": "Lista básica incluida; puedes ampliarla con blocklist.txt.",
                },
                {
                    "key": "ignore_certificate_errors",
                    "type": "bool",
                    "label": "Ignorar errores de certificado (inseguro)",
                },
                {
                    "key": "privacy_referrer_policy",
                    "type": "select",
                    "label": "Política de referrer",
                    "options": [
                        ("strict-origin-when-cross-origin", "Estricta (recomendada)"),
                        ("strict-origin", "Solo origen estricto"),
                        ("same-origin", "Solo el mismo sitio"),
                        ("no-referrer", "Ninguna referencia"),
                    ],
                },
                {
                    "key": "privacy_dns_prefetch",
                    "type": "bool",
                    "label": "Permitir resolución DNS anticipada",
                },
                {
                    "key": "privacy_hyperlink_auditing",
                    "type": "bool",
                    "label": "Permitir auditoría de enlaces (ping)",
                },
                {
                    "key": "privacy_insecure_geolocation",
                    "type": "bool",
                    "label": "Permitir geolocalización en sitios HTTP",
                },
                {
                    "key": "privacy_local_remote_urls",
                    "type": "bool",
                    "label": "Permitir que archivos locales accedan a la red",
                },
            ],
            "content": (
                '<div class="actions-row"><button class="btn danger" data-action="clear-data">'
                f'{_icon("trash")} Borrar datos de navegación</button></div>'
            ),
        },
        {
            "id": "downloads",
            "title": "Descargas",
            "desc": "Carpeta y comportamiento de las descargas.",
            "icon": "download",
            "fields": [
                {
                    "key": "download_dir",
                    "type": "text",
                    "label": "Carpeta de descargas",
                    "placeholder": "Vacío = carpeta del sistema",
                    "action": "pick-download-dir",
                    "action_label": "Elegir…",
                },
                {
                    "key": "ask_download_dir",
                    "type": "bool",
                    "label": "Preguntar dónde guardar cada archivo",
                },
            ],
            "content": (
                '<div class="actions-row"><button class="btn ghost" data-action="open-downloads">'
                f'{_icon("external")} Abrir carpeta de descargas</button></div>'
            ),
        },
        {
            "id": "extensions",
            "title": "Extensiones",
            "desc": "Complementos MV3 instalados en este perfil.",
            "icon": "extensions",
            "fields": [],
            "content": (
                '<div id="installed-extensions" class="extension-list">Cargando extensiones…</div>'
                '<div class="actions-row">'
                '<button class="btn primary" data-action="open-store">'
                f'{_icon("extensions")} Abrir tienda de extensiones</button>'
                '<button class="btn ghost" data-action="install-file">Instalar .zip…</button>'
                '<button class="btn ghost" data-action="install-folder">Instalar carpeta…</button>'
                "</div>"
            ),
        },
        {
            "id": "profiles",
            "title": "Perfiles",
            "desc": "Cada perfil guarda sus propios datos, cookies y extensiones.",
            "icon": "profiles",
            "fields": [],
            "content": (
                '<div id="profile-summary" class="muted">Cargando perfil…</div>'
                '<div class="actions-row"><button class="btn primary" data-action="open-profiles">'
                f'{_icon("profiles")} Gestionar perfiles</button></div>'
            ),
        },
        {
            "id": "about",
            "title": "Acerca de Pedrozilla",
            "desc": "Versión, motor y rutas del perfil activo.",
            "icon": "info",
            "fields": [],
            "content": '<div id="about-grid" class="info-grid"></div>',
        },
    ]


def settings_values(settings: Any) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for section in settings_schema():
        for field in section["fields"]:
            key = field["key"]
            values[key] = settings.get(key, "")
    return values


def _render_field(field: dict[str, Any], values: dict[str, Any]) -> str:
    key = str(field["key"])
    label = str(field.get("label") or key)
    hint = str(field.get("hint") or "")
    value = values.get(key, "")
    field_id = f"field-{key}"
    search = f"{label} {hint} {key}".casefold()
    control = ""

    if field["type"] == "bool":
        checked = " checked" if bool(value) else ""
        control = (
            f'<label class="switch" for="{field_id}">'
            f'<input id="{field_id}" type="checkbox" data-key="{_esc(key)}"{checked}>'
            '<span class="track"><span class="thumb"></span></span></label>'
        )
    elif field["type"] == "select":
        options = "".join(
            f'<option value="{_esc(option_value)}"'
            f'{" selected" if str(option_value) == str(value) else ""}>'
            f"{_esc(option_label)}</option>"
            for option_value, option_label in field.get("options", [])
        )
        control = (
            f'<select id="{field_id}" data-key="{_esc(key)}">{options}</select>'
        )
    else:
        input_type = str(field["type"])
        scale = float(field.get("scale") or 1)
        display = value
        if field["type"] == "number":
            try:
                display = float(value) * scale
            except (TypeError, ValueError):
                display = value
            if scale == 100 and isinstance(display, float) and display.is_integer():
                display = int(display)
        extra = ""
        for attribute in ("min", "max", "step"):
            if attribute in field:
                extra += f' {attribute}="{_esc(field[attribute])}"'
        suffix = (
            f'<span class="suffix">{_esc(field["suffix"])}</span>'
            if field.get("suffix")
            else ""
        )
        control = (
            f'<span class="input-wrap"><input id="{field_id}" type="{input_type}" '
            f'data-key="{_esc(key)}" data-scale="{scale:g}" '
            f'value="{_esc(display)}"{extra} placeholder="{_esc(field.get("placeholder", ""))}">'
            f"{suffix}</span>"
        )
        if field.get("action"):
            control += (
                f'<button class="btn ghost compact" data-action="{_esc(field["action"])}">'
                f'{_esc(field.get("action_label") or "Elegir…")}</button>'
            )

    return (
        f'<div class="setting-row" data-search="{_esc(search)}">'
        f'<div class="row-text"><label for="{field_id}">{_esc(label)}</label>'
        f'{"<p class=hint>" + _esc(hint) + "</p>" if hint else ""}</div>'
        f'<div class="control">{control}</div></div>'
    )


def _render_settings(values: dict[str, Any]) -> str:
    sections = []
    tabs = []
    for section in settings_schema():
        section_id = f"sec-{section['id']}"
        tabs.append(
            f'<button class="subtab" data-target="{section_id}">'
            f'{_icon(str(section.get("icon") or "info"), 16)}<span>{_esc(section["title"])}</span>'
            "</button>"
        )
        rows = "".join(_render_field(field, values) for field in section["fields"])
        sections.append(
            f'<section class="settings-section card" id="{section_id}" '
            f'data-section="{_esc(section["id"])}">'
            '<div class="section-head">'
            f'<span class="section-icon">{_icon(str(section.get("icon") or "info"))}</span>'
            f'<div><h2>{_esc(section["title"])}</h2><p>{_esc(section.get("desc", ""))}</p></div>'
            "</div>"
            f"{rows}{section.get('content', '')}</section>"
        )
    return (
        '<div class="settings-tools">'
        '<div class="search-field">'
        f'{_icon("search", 17)}<input id="settings-search" type="search" '
        'placeholder="Buscar ajustes…" autocomplete="off"></div>'
        '<button class="btn ghost compact" data-action="reset-settings">'
        f'{_icon("refresh", 16)} Restablecer</button>'
        "</div>"
        '<div class="settings-layout">'
        f'<aside class="subtabs">{"".join(tabs)}</aside>'
        f'<div class="settings-body">{"".join(sections)}</div>'
        "</div>"
    )


# ---------------------------------------------------------------------------
# Plantilla común
# ---------------------------------------------------------------------------

_BASE_CSS = r"""
:root{--input-bg:var(--surface-elevated);--input-border:var(--border);--button-bg:var(--surface-elevated)}
*{box-sizing:border-box}
html,body{margin:0;min-height:100%}
body{
  font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  font-size:14px;line-height:1.45;color:var(--text);
  background:
    radial-gradient(900px 520px at 100% -10%,var(--accent-soft) 0%,transparent 62%),
    radial-gradient(700px 480px at -10% 110%,var(--selected) 0%,transparent 60%),
    var(--bg);
  background-attachment:fixed;
}
button,input,select{font:inherit}
button{cursor:pointer}
a{color:var(--accent)}
[hidden]{display:none!important}
.ico{flex:none;display:inline-block;vertical-align:-3px}
.shell{display:flex;min-height:100vh}
.sidebar{
  width:252px;flex:none;position:sticky;top:0;height:100vh;overflow:auto;
  display:flex;flex-direction:column;gap:4px;padding:18px 14px 22px;
  background:var(--glass);border-right:1px solid var(--border);
  backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
}
.brand{display:flex;align-items:center;gap:10px;padding:6px 10px 20px}
.logo{
  width:34px;height:34px;border-radius:var(--radius-md);display:grid;place-items:center;
  background:transparent;box-shadow:none;overflow:hidden;
}
.logo img{width:100%;height:100%;object-fit:contain;display:block}
.brand-text{display:flex;flex-direction:column;line-height:1.15}
.brand-text strong{font-size:15px;letter-spacing:-.01em}
.brand-text span{font-size:11px;color:var(--text-muted)}
.nav-label{
  font-size:10px;font-weight:750;letter-spacing:.09em;text-transform:uppercase;
  color:var(--text-muted);padding:12px 12px 6px;
}
.navlink{
  display:flex;align-items:center;gap:10px;width:100%;padding:9px 12px;border:1px solid transparent;
  border-radius:var(--radius-md);background:transparent;color:var(--text);
  font-size:13px;font-weight:600;text-align:left;
}
.navlink:hover{background:var(--hover)}
.navlink.active{
  background:var(--selected);color:var(--selected-text);border-color:var(--accent);
  box-shadow:var(--shadow);
}
.sidebar-foot{margin-top:auto;padding:14px 12px 0;color:var(--text-muted);font-size:11px}
.sidebar-foot code{font-size:10px;word-break:break-all}
.main{flex:1;min-width:0;max-width:1120px;padding:32px clamp(20px,4vw,56px) 72px}
.page-head{margin:0 0 22px}
.eyebrow{
  display:inline-flex;align-items:center;gap:7px;padding:4px 10px;border-radius:var(--radius-pill);
  background:var(--accent-soft);color:var(--text);font-size:11px;font-weight:700;
  letter-spacing:.04em;text-transform:uppercase;margin-bottom:10px;
}
.page-head h1{margin:0;font-size:clamp(26px,3vw,34px);line-height:1.1;letter-spacing:-.03em}
.page-head p{margin:8px 0 0;color:var(--text-muted);max-width:70ch}
.card{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);
  box-shadow:var(--shadow);padding:20px;margin-bottom:16px;
}
.card h2{margin:0;font-size:16px;letter-spacing:-.01em}
.section-head{display:flex;gap:12px;align-items:flex-start;margin-bottom:8px}
.section-head p{margin:3px 0 0;color:var(--text-muted);font-size:12px}
.section-icon{
  width:34px;height:34px;flex:none;display:grid;place-items:center;border-radius:var(--radius-md);
  background:var(--accent-soft);color:var(--text);
}
.btn{
  display:inline-flex;align-items:center;justify-content:center;gap:7px;
  border:1px solid var(--border);background:var(--button-bg,var(--surface-elevated));
  color:var(--text);border-radius:var(--radius-md);padding:8px 14px;font-size:13px;font-weight:650;
}
.btn:hover{background:var(--hover);border-color:var(--border-strong)}
.btn:active{transform:translateY(1px)}
.btn.primary{background:var(--accent);border-color:transparent;color:var(--accent-text)}
.btn.primary:hover{filter:brightness(1.06)}
.btn.ghost{background:transparent}
.btn.danger{background:transparent;border-color:var(--danger);color:var(--danger)}
.btn.danger:hover{background:var(--danger);color:var(--accent-text)}
.btn.compact{padding:7px 11px;font-size:12px}
.btn:disabled{opacity:.55;cursor:not-allowed;transform:none}
.btn .ico{width:16px;height:16px}
.muted{color:var(--text-muted);font-size:12px}
.actions-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.info-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px}
.info-item{background:var(--surface-elevated);border:1px solid var(--border);border-radius:var(--radius-md);padding:12px}
.info-item span{display:block;font-size:10px;font-weight:750;letter-spacing:.07em;text-transform:uppercase;color:var(--text-muted)}
.info-item strong{display:block;margin-top:4px;font-size:13px;overflow-wrap:anywhere}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:11px}
.badge{
  display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:var(--radius-pill);
  background:var(--accent-soft);color:var(--text);font-size:10px;font-weight:750;
}
.badge.off{background:var(--hover);color:var(--text-muted)}
.toast{
  position:fixed;right:20px;bottom:20px;z-index:50;max-width:min(420px,calc(100vw - 40px));
  padding:12px 16px;border-radius:var(--radius-md);border:1px solid var(--border);
  background:var(--surface-elevated);box-shadow:var(--shadow);font-size:13px;
  opacity:0;transform:translateY(10px);pointer-events:none;transition:opacity .14s ease,transform .14s ease;
}
.toast.show{opacity:1;transform:none}
.toast.error{border-color:var(--danger);color:var(--danger)}
dialogs{display:contents}
.modal{
  border:1px solid var(--border);border-radius:var(--radius-lg);padding:0;color:var(--text);
  background:var(--surface-elevated);box-shadow:var(--shadow);width:min(430px,calc(100vw - 32px));
}
.modal::backdrop{background:var(--shadow-color);backdrop-filter:blur(4px)}
.modal form{padding:20px}
.modal h3{margin:0 0 8px;font-size:17px;letter-spacing:-.01em}
.modal p{margin:0 0 14px;color:var(--text-muted);font-size:13px}
.modal input{
  width:100%;background:var(--input-bg);color:var(--text);border:1px solid var(--input-border);
  border-radius:var(--radius-md);padding:9px 12px;outline:none;
}
.modal input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-ring)}
.modal-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:18px}
@media (max-width:820px){
  .shell{display:block}
  .sidebar{position:static;width:auto;height:auto;flex-direction:row;align-items:center;overflow:auto;padding:10px}
  .brand{padding:4px 8px}.brand-text,.nav-label,.sidebar-foot{display:none}
  .navlink{width:auto;white-space:nowrap}.main{padding:22px 16px 60px}
}
"""

_SETTINGS_CSS = r"""
.settings-tools{display:flex;gap:10px;align-items:center;margin-bottom:16px}
.search-field{
  flex:1;display:flex;align-items:center;gap:8px;padding:0 12px;
  background:var(--input-bg);border:1px solid var(--input-border);border-radius:var(--radius-md);
  color:var(--text-muted);
}
.search-field:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-ring)}
.search-field input{
  flex:1;border:0;outline:0;background:transparent;color:var(--text);padding:9px 0;font-size:13px;
}
.settings-layout{display:grid;grid-template-columns:210px minmax(0,1fr);gap:18px;align-items:start}
.subtabs{position:sticky;top:20px;display:flex;flex-direction:column;gap:2px}
.subtab{
  display:flex;align-items:center;gap:9px;width:100%;padding:8px 10px;border:1px solid transparent;
  border-radius:var(--radius-sm);background:transparent;color:var(--text-muted);
  font-size:12.5px;font-weight:650;text-align:left;
}
.subtab:hover{background:var(--hover);color:var(--text)}
.subtab.active{background:var(--selected);color:var(--selected-text);border-color:var(--border)}
.settings-body{min-width:0}
.settings-section{scroll-margin-top:18px}
.setting-row{
  display:flex;align-items:center;justify-content:space-between;gap:18px;
  padding:12px 0;border-top:1px solid var(--border);
}
.setting-row:first-of-type{border-top:0}
.row-text{min-width:0;max-width:58ch}
.row-text label{font-weight:650;font-size:13px}
.hint{margin:3px 0 0;color:var(--text-muted);font-size:12px;line-height:1.4}
.control{display:flex;align-items:center;gap:8px;flex:none}
.control select,.control input[type=text],.control input[type=number],.control input[type=color]{
  background:var(--input-bg);color:var(--text);border:1px solid var(--input-border);
  border-radius:var(--radius-md);padding:8px 11px;outline:none;min-width:180px;max-width:280px;
}
.control select:focus,.control input:focus{
  border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-ring);background:var(--surface-elevated);
}
.control input[type=color]{min-width:56px;width:56px;height:38px;padding:3px}
.input-wrap{display:flex;align-items:center;gap:6px}
.suffix{color:var(--text-muted);font-size:12px}
.switch{position:relative;display:inline-flex;flex:none}
.switch input{position:absolute;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}
.track{
  width:44px;height:24px;border-radius:var(--radius-pill);background:var(--border);
  border:1px solid var(--border);transition:background .14s ease,border-color .14s ease;
  display:block;position:relative;
}
.thumb{
  position:absolute;top:2px;left:2px;width:18px;height:18px;border-radius:50%;
  background:var(--surface-elevated);box-shadow:var(--shadow);transition:transform .14s ease;
}
.switch input:checked + .track{background:var(--accent);border-color:var(--accent)}
.switch input:checked + .track .thumb{transform:translateX(20px);background:var(--accent-text)}
.switch input:focus-visible + .track{box-shadow:0 0 0 3px var(--focus-ring)}
.extension-item{
  display:flex;align-items:center;justify-content:space-between;gap:14px;padding:11px 0;
  border-top:1px solid var(--border);
}
.extension-item:first-child{border-top:0}
.extension-name{font-weight:650;font-size:13px}
.extension-meta{color:var(--text-muted);font-size:11.5px;margin-top:2px}
@media (max-width:900px){
  .settings-layout{grid-template-columns:1fr}
  .subtabs{position:static;flex-direction:row;flex-wrap:wrap}
  .subtab{width:auto}
  .setting-row{align-items:flex-start;flex-direction:column;gap:8px}
  .control{width:100%}
  .control select,.control input[type=text],.control input[type=number]{max-width:none;width:100%;min-width:0}
}
"""

_PROFILES_CSS = r"""
.profile-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.profile-card{padding:18px;display:flex;flex-direction:column;gap:12px;margin:0}
.profile-top{display:flex;align-items:center;gap:12px}
.avatar{
  width:46px;height:46px;flex:none;border-radius:var(--radius-md);display:grid;place-items:center;
  background:var(--accent-soft);color:var(--accent-text);font-size:20px;font-weight:800;
}
.profile-name{font-size:15px;font-weight:750;letter-spacing:-.01em}
.profile-sub{color:var(--text-muted);font-size:11.5px;margin-top:2px}
.profile-badges{display:flex;flex-wrap:wrap;gap:5px}
.profile-paths{
  background:var(--surface-elevated);border:1px solid var(--border);border-radius:var(--radius-sm);
  padding:9px 11px;color:var(--text-muted);font-size:11px;overflow-wrap:anywhere;
}
.profile-paths b{color:var(--text);font-weight:650}
.profile-actions{display:flex;flex-wrap:wrap;gap:7px;margin-top:auto}
.create-profile{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.create-profile input{
  flex:1;min-width:200px;background:var(--input-bg);color:var(--text);
  border:1px solid var(--input-border);border-radius:var(--radius-md);padding:9px 12px;outline:none;
}
.create-profile input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-ring)}
"""

_STORE_CSS = r"""
.store-toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:16px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{
  border:1px solid var(--border);background:transparent;color:var(--text-muted);
  border-radius:var(--radius-pill);padding:5px 11px;font-size:12px;font-weight:650;
}
.chip:hover{background:var(--hover);color:var(--text)}
.chip.active{background:var(--selected);color:var(--selected-text);border-color:var(--accent)}
.store-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.store-card{display:flex;flex-direction:column;gap:12px;margin:0;padding:18px}
.store-top{display:flex;align-items:flex-start;gap:12px}
.store-icon{
  width:44px;height:44px;flex:none;border-radius:var(--radius-md);display:grid;place-items:center;
  background:var(--accent-soft);color:var(--text);font-size:16px;font-weight:800;letter-spacing:-.02em;
}
.store-name{font-size:14.5px;font-weight:750;letter-spacing:-.01em}
.store-author{color:var(--text-muted);font-size:11.5px;margin-top:2px}
.store-desc{color:var(--text-muted);font-size:12.5px;line-height:1.45;min-height:54px}
.store-tags{display:flex;flex-wrap:wrap;gap:5px}
.store-tags .badge{background:var(--hover);color:var(--text-muted);font-weight:650}
.store-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:auto}
.store-license{color:var(--text-muted);font-size:10.5px}
.progress{height:6px;border-radius:var(--radius-pill);background:var(--hover);overflow:hidden}
.progress span{display:block;height:100%;width:0;background:var(--accent);transition:width .16s ease}
.store-status{font-size:11.5px;color:var(--text-muted);min-height:16px}
.installed-list{display:flex;flex-direction:column}
.installed-row{
  display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;
  border-top:1px solid var(--border);
}
.installed-row:first-child{border-top:0}
.warning{
  border:1px solid var(--danger);border-radius:var(--radius-md);padding:12px 14px;
  color:var(--danger);font-size:12.5px;margin-bottom:16px;
}
"""

_COMMON_JS = r"""
(function(){
  var PZ = window.PZ = {bridge:null, page:document.body.dataset.page||"", waiting:[]};
  function q(sel, root){ return (root||document).querySelector(sel); }
  function qa(sel, root){ return Array.prototype.slice.call((root||document).querySelectorAll(sel)); }
  PZ.q=q; PZ.qa=qa;
  PZ.esc=function(value){
    return String(value==null?"":value).replace(/[&<>"']/g,function(ch){
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch];
    });
  };
  PZ.toast=function(message,error){
    var el=q("#toast");
    if(!el) return;
    el.textContent=message||"";
    el.classList.toggle("error",!!error);
    el.classList.add("show");
    clearTimeout(PZ._toastTimer);
    PZ._toastTimer=setTimeout(function(){ el.classList.remove("show"); },3200);
  };
  PZ.parse=function(value,fallback){
    try{ return JSON.parse(value); }catch(e){ return fallback; }
  };
  PZ.whenBridge=function(fn){
    if(PZ.bridge){ fn(PZ.bridge); }
    else{ PZ.waiting.push(fn); }
  };
  PZ.modal=function(options){
    options=options||{};
    return new Promise(function(resolve){
      var dialog=q("#modal");
      if(!dialog){ resolve(window.confirm(options.message||"¿Continuar?")); return; }
      var input=q("#modal-input");
      q("#modal-title").textContent=options.title||"Pedrozilla";
      q("#modal-message").textContent=options.message||"";
      input.hidden=options.value==null;
      input.value=options.value==null?"":options.value;
      input.placeholder=options.placeholder||"";
      q("#modal-ok").textContent=options.ok||"Aceptar";
      q("#modal-cancel").textContent=options.cancel||"Cancelar";
      function close(result){ try{ dialog.close(); }catch(e){} resolve(result); }
      q("#modal-ok").onclick=function(){ close(options.value==null?true:input.value.trim()); };
      q("#modal-cancel").onclick=function(){ close(null); };
      dialog.oncancel=function(event){ event.preventDefault(); close(null); };
      dialog.showModal();
      if(options.value!=null){ setTimeout(function(){ input.focus(); input.select(); },30); }
    });
  };
  PZ.fire=function(method,args){
    var bridge=PZ.bridge;
    if(!bridge||typeof bridge[method]!=="function"){ return; }
    bridge[method].apply(bridge,args||[]);
  };
  PZ.request=function(method,args,onDone){
    var bridge=PZ.bridge;
    if(!bridge||typeof bridge[method]!=="function"){
      if(onDone){ onDone(JSON.stringify({ok:false,message:"El puente interno no está disponible."})); }
      return;
    }
    args=(args||[]).slice();
    args.push(function(result){ if(onDone){ onDone(result); } });
    bridge[method].apply(bridge,args);
  };
  PZ.nav=function(target){
    if(target==="newtab"){ PZ.fire("openNewTab"); return; }
    PZ.fire("openPage",[target]);
  };
  qa("[data-nav]").forEach(function(button){
    button.addEventListener("click",function(){ PZ.nav(button.dataset.nav); });
  });
  function toastResult(result,okMessage){
    var data=PZ.parse(result,{ok:false,message:String(result||"Error")});
    PZ.toast(data.message||(data.ok?okMessage||"Hecho": "No se pudo completar la operación"),!data.ok);
    return data;
  }
  PZ.toastResult=toastResult;
  function init(bridge){
    PZ.bridge=bridge;
    if(bridge.extensionsChanged){ bridge.extensionsChanged.connect(function(){
      if(window.initExtensionsSection){ window.initExtensionsSection(); }
      if(window.refreshStore){ window.refreshStore(); }
    }); }
    if(bridge.storeProgress){ bridge.storeProgress.connect(function(id,received,total){
      if(window.onStoreProgress){ window.onStoreProgress(id,received,total); }
    }); }
    if(bridge.storeState){ bridge.storeState.connect(function(id,status,message){
      if(window.onStoreState){ window.onStoreState(id,status,message); }
    }); }
    document.body.classList.add("connected");
    PZ.waiting.splice(0).forEach(function(fn){ try{ fn(bridge); }catch(e){ console.error(e); } });
  }
  function boot(){
    if(typeof QWebChannel==="undefined"||!window.qt||!qt.webChannelTransport){
      document.body.classList.add("no-bridge");
      return;
    }
    new QWebChannel(qt.webChannelTransport,function(channel){ init(channel.objects.pedrozilla); });
  }
  if(document.readyState==="loading"){ document.addEventListener("DOMContentLoaded",boot); }
  else{ boot(); }
})();
"""


def _shell(
    page: str,
    title: str,
    subtitle: str,
    content: str,
    *,
    theme: str = "modern",
    accent: str | None = None,
    extra_css: str = "",
    script: str = "",
    eyebrow: str = "Pedrozilla",
) -> str:
    values = css_vars(theme, accent or DEFAULT_ACCENT)
    template = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__ · Pedrozilla</title>
<style>
__CSS_VARS__
__BASE_CSS__
__EXTRA_CSS__
</style>
</head>
<body data-page="__PAGE__">
<div class="shell">
  <aside class="sidebar">
    <div class="brand">
      <div class="logo"><img src="__LOGO__" alt="Pedrozilla"></div>
      <div class="brand-text"><strong>Pedrozilla</strong><span>Ajustes y perfil</span></div>
    </div>
    <div class="nav-label">Navegador</div>
    __NAV__
    <div class="sidebar-foot">
      <div class="mono">__URL__</div>
    </div>
  </aside>
  <main class="main">
    <header class="page-head">
      <span class="eyebrow">__EYEBROW__</span>
      <h1>__HEADING__</h1>
      <p>__SUBTITLE__</p>
    </header>
    __CONTENT__
  </main>
</div>
<div id="toast" class="toast" role="status" aria-live="polite"></div>
<dialog id="modal" class="modal">
  <form method="dialog" onsubmit="return false">
    <h3 id="modal-title">Pedrozilla</h3>
    <p id="modal-message"></p>
    <input id="modal-input" type="text" hidden>
    <div class="modal-actions">
      <button type="button" id="modal-cancel" class="btn ghost">Cancelar</button>
      <button type="button" id="modal-ok" class="btn primary">Aceptar</button>
    </div>
  </form>
</dialog>
<script>__QWEBCHANNEL_JS__</script>
<script>__COMMON_JS__</script>
<script>__PAGE_JS__</script>
</body>
</html>"""
    return (
        template.replace("__TITLE__", _esc(title))
        .replace("__CSS_VARS__", values)
        .replace("__BASE_CSS__", _BASE_CSS)
        .replace("__EXTRA_CSS__", extra_css)
        .replace("__PAGE__", _esc(page))
        .replace("__NAV__", _nav_html(page))
        .replace("__LOGO__", logo_data_uri())
        .replace("__URL__", _esc(PAGE_URLS.get(page, "")))
        .replace("__EYEBROW__", _esc(eyebrow))
        .replace("__HEADING__", _esc(title))
        .replace("__SUBTITLE__", _esc(subtitle))
        .replace("__CONTENT__", content)
        .replace("__QWEBCHANNEL_JS__", QWEBCHANNEL_JS)
        .replace("__COMMON_JS__", _COMMON_JS)
        .replace("__PAGE_JS__", script)
    )


# ---------------------------------------------------------------------------
# Ajustes
# ---------------------------------------------------------------------------

_SETTINGS_JS = r"""
(function(){
  var PZ=window.PZ, q=PZ.q, qa=PZ.qa;
  function readValue(el){
    var scale=Number(el.dataset.scale||1)||1;
    if(el.type==="checkbox"){ return !!el.checked; }
    if(el.type==="number"){ var n=Number(el.value); return isNaN(n)?0:n/scale; }
    return el.value;
  }
  function save(el){
    var key=el.dataset.key;
    if(!key) return;
    PZ.request("setSetting",[key,JSON.stringify(readValue(el))],function(result){
      var data=PZ.parse(result,{ok:false,message:String(result||"Error")});
      if(!data.ok){ PZ.toast(data.message||"No se pudo guardar el ajuste",true); }
      else{ PZ.toast("Ajuste guardado"); }
    });
  }
  function markTab(id){
    qa(".subtab").forEach(function(tab){ tab.classList.toggle("active",tab.dataset.target===id); });
  }
  function init(){
    qa("[data-key]").forEach(function(el){ el.addEventListener("change",function(){ save(el); }); });
    qa(".subtab").forEach(function(tab){
      tab.addEventListener("click",function(){
        var target=document.getElementById(tab.dataset.target);
        if(target){ target.scrollIntoView({behavior:"smooth",block:"start"}); markTab(tab.dataset.target); }
      });
    });
    var observer=new IntersectionObserver(function(entries){
      entries.forEach(function(entry){ if(entry.isIntersecting){ markTab(entry.target.id); } });
    },{rootMargin:"-20% 0px -70% 0px"});
    qa(".settings-section").forEach(function(section){ observer.observe(section); });
    var search=q("#settings-search");
    if(search){
      search.addEventListener("input",function(){
        var text=search.value.trim().toLowerCase();
        qa(".setting-row").forEach(function(row){
          row.hidden=!!text&&(row.dataset.search||"").indexOf(text)===-1;
        });
        qa(".settings-section").forEach(function(section){
          var rows=qa(".setting-row",section);
          var visible=rows.some(function(row){ return !row.hidden; });
          section.hidden=!!text&&!visible;
        });
      });
    }
    qa("[data-action]").forEach(function(button){
      button.addEventListener("click",function(){ action(button.dataset.action,button); });
    });
    PZ.whenBridge(function(bridge){
      bridge.getSettings(function(json){
        var data=PZ.parse(json,{});
        qa("[data-key]").forEach(function(el){
          var key=el.dataset.key;
          if(!(key in data)) return;
          var value=data[key];
          if(el.type==="checkbox"){ el.checked=!!value; return; }
          var scale=Number(el.dataset.scale||1)||1;
          el.value=el.type==="number"?String(Number(value)*scale):String(value==null?"":value);
        });
      });
      bridge.getEnvironment(function(json){
        var env=PZ.parse(json,{});
        renderAbout(env);
        var summary=q("#profile-summary");
        if(summary){
          summary.innerHTML="Perfil activo: <strong>"+PZ.esc(env.profile_name||"Personal")+"</strong>"+
            "<br><span class=\"mono\">"+PZ.esc(env.config||"")+"</span>";
        }
        initExtensionSection();
      });
    });
  }
  function renderAbout(env){
    var grid=q("#about-grid");
    if(!grid) return;
    var items=[
      ["Versión",env.version||""],
      ["Motor",env.engine||""],
      ["Perfil",env.profile_name||"Personal"],
      ["Ajustes compartidos",env.settings||""],
      ["Configuración",env.config||""],
      ["Datos del perfil",env.data||""],
      ["Web del proyecto",env.homepage||""]
    ];
    grid.innerHTML=items.map(function(item){
      return "<div class=\"info-item\"><span>"+PZ.esc(item[0])+"</span><strong class=\""+
        (item[0].indexOf("Configuración")>=0||item[0].indexOf("Datos")>=0?"mono":"")+"\">"+
        PZ.esc(item[1])+"</strong></div>";
    }).join("");
  }
  function initExtensionSection(){ if(window.initExtensionsSection){ window.initExtensionsSection(); } }
  window.initExtensionsSection=function(){
    var host=q("#installed-extensions");
    if(!host) return;
    PZ.request("getInstalledExtensions",[],function(result){
      var data=PZ.parse(result,{extensions:[]});
      var items=data.extensions||[];
      if(!items.length){
        host.innerHTML="<div class=\"muted\">Todavía no hay extensiones instaladas. La tienda local incluye una selección de código abierto.</div>";
        return;
      }
      host.innerHTML=items.map(function(ext){
        return "<div class=\"extension-item\"><div><div class=\"extension-name\">"+PZ.esc(ext.name)+
          "</div><div class=\"extension-meta\">"+PZ.esc(ext.error||ext.state||"")+"</div></div>"+
          "<label class=\"switch\"><input type=\"checkbox\" data-ext-toggle=\""+PZ.esc(ext.id)+"\" "+
          (ext.enabled?"checked":"")+"><span class=\"track\"><span class=\"thumb\"></span></span></label></div>";
      }).join("");
      qa("[data-ext-toggle]").forEach(function(input){
        input.addEventListener("change",function(){
          PZ.request("setExtensionEnabled",[input.dataset.extToggle,input.checked],function(res){
            PZ.toastResult(res,"Extensión actualizada");
          });
        });
      });
    });
  };
  function action(name,button){
    if(name==="open-store"){ PZ.request("openPage",["extensions"]); return; }
    if(name==="open-profiles"){ PZ.request("openPage",["profiles"]); return; }
    if(name==="open-downloads"){ PZ.request("openDownloadsFolder"); return; }
    if(name==="pick-download-dir"){
      PZ.request("pickDownloadDir",[],function(result){
        var data=PZ.parse(result,{ok:false});
        if(data.ok&&data.path){ var field=q("#field-download_dir"); if(field){ field.value=data.path; field.dispatchEvent(new Event("change")); } }
      });
      return;
    }
    if(name==="install-file"){ PZ.request("installFromFile",[],function(res){ PZ.toastResult(res,"Extensión instalada"); initExtensionSection(); }); return; }
    if(name==="install-folder"){ PZ.request("installFromFolder",[],function(res){ PZ.toastResult(res,"Extensión instalada"); initExtensionSection(); }); return; }
    if(name==="clear-data"){
      PZ.modal({title:"Borrar datos de navegación",message:"Se borrarán cookies, caché e historial de este perfil. Esta acción no se puede deshacer.",ok:"Borrar"}).then(function(confirmed){
        if(!confirmed) return;
        PZ.request("clearBrowsingData",[],function(){ PZ.toast("Datos de navegación borrados"); });
      });
      return;
    }
    if(name==="reset-settings"){
      PZ.modal({title:"Restablecer ajustes",message:"Se restaurarán todos los ajustes de este perfil a sus valores originales.",ok:"Restablecer"}).then(function(confirmed){
        if(!confirmed) return;
        PZ.request("resetSettings",[],function(result){
          PZ.toastResult(result,"Ajustes restablecidos");
          setTimeout(function(){ PZ.request("reloadInternalPages"); },250);
        });
      });
    }
  }
  PZ.whenBridge(function(){ init(); });
})();
"""


def settings_html(
    *,
    theme: str = "modern",
    accent: str | None = None,
    settings: Any,
    version: str,
    profile_name: str,
    incognito: bool = False,
) -> str:
    values = settings_values(settings)
    subtitle = (
        "Ventana privada: los ajustes se guardan en el perfil, pero esta ventana "
        "no conserva cookies, historial ni caché."
        if incognito
        else "Preferencias del perfil «" + profile_name + "». Los cambios se guardan al instante."
    )
    return _shell(
        "settings",
        "Ajustes",
        subtitle,
        _render_settings(values),
        theme=theme,
        accent=accent,
        extra_css=_SETTINGS_CSS,
        script=_SETTINGS_JS,
        eyebrow="Pedrozilla " + version,
    )


# ---------------------------------------------------------------------------
# Perfiles
# ---------------------------------------------------------------------------

_PROFILES_JS = r"""
(function(){
  var PZ=window.PZ, q=PZ.q, qa=PZ.qa, state=null;
  function fmt(ts){
    if(!ts) return "Perfil del sistema";
    try{ return new Date(ts*1000).toLocaleString("es-ES",{dateStyle:"medium",timeStyle:"short"}); }
    catch(e){ return new Date(ts*1000).toLocaleString(); }
  }
  function render(data){
    state=data||{profiles:[]};
    var host=q("#profile-list");
    if(!host) return;
    host.innerHTML=(state.profiles||[]).map(function(profile){
      var badges=[];
      if(profile.current){ badges.push("<span class=\"badge\">En uso</span>"); }
      if(profile.default){ badges.push("<span class=\"badge\">Predeterminado</span>"); }
      if(profile.legacy){ badges.push("<span class=\"badge off\">Sistema</span>"); }
      var initial=PZ.esc((profile.name||"P").trim().slice(0,1).toUpperCase());
      return "<article class=\"card profile-card\"><div class=\"profile-top\">"+
        "<div class=\"avatar\">"+initial+"</div><div><div class=\"profile-name\">"+PZ.esc(profile.name)+
        "</div><div class=\"profile-sub\">Creado: "+PZ.esc(fmt(profile.created))+"</div>"+
        "<div class=\"profile-sub\">Último uso: "+PZ.esc(fmt(profile.last_used))+"</div></div></div>"+
        "<div class=\"profile-badges\">"+badges.join("")+"</div>"+
        "<div class=\"profile-paths\"><b>Configuración</b><br>"+PZ.esc(profile.config)+
        "<br><b>Datos</b><br>"+PZ.esc(profile.data)+"</div>"+
        "<div class=\"profile-actions\">"+
        "<button class=\"btn primary compact\" data-profile=\"launch\" data-id=\""+PZ.esc(profile.id)+"\">Abrir</button>"+
        "<button class=\"btn ghost compact\" data-profile=\"default\" data-id=\""+PZ.esc(profile.id)+"\">Usar al iniciar</button>"+
        "<button class=\"btn ghost compact\" data-profile=\"rename\" data-id=\""+PZ.esc(profile.id)+"\" data-name=\""+PZ.esc(profile.name)+"\">Renombrar</button>"+
        (profile.legacy?"":"<button class=\"btn danger compact\" data-profile=\"delete\" data-id=\""+PZ.esc(profile.id)+"\" data-name=\""+PZ.esc(profile.name)+"\">Borrar</button>")+
        "</div></article>";
    }).join("");
    qa("[data-profile]").forEach(function(button){
      button.addEventListener("click",function(){ act(button.dataset.profile,button); });
    });
  }
  function refresh(){
    PZ.request("getProfiles",[],function(result){ render(PZ.parse(result,{profiles:[]})); });
  }
  function act(action,button){
    var id=button.dataset.id||"";
    if(action==="launch"){
      PZ.request("launchProfile",[id],function(result){
        var data=PZ.toastResult(result,"Abriendo el perfil en una ventana nueva…");
        if(data.ok){ refresh(); }
      });
      return;
    }
    if(action==="default"){
      PZ.request("setDefaultProfile",[id],function(result){ PZ.toastResult(result,"Perfil predeterminado actualizado"); refresh(); });
      return;
    }
    if(action==="rename"){
      PZ.modal({title:"Renombrar perfil",message:"Escribe el nuevo nombre del perfil.",value:button.dataset.name||"",ok:"Guardar"}).then(function(name){
        if(name==null||name==="") return;
        PZ.request("renameProfile",[id,name],function(result){ PZ.toastResult(result,"Perfil renombrado"); refresh(); });
      });
      return;
    }
    if(action==="delete"){
      PZ.modal({title:"Borrar perfil",message:"Se borrarán los ajustes, el historial, las cookies y las extensiones de «"+(button.dataset.name||"")+"».",ok:"Borrar"}).then(function(confirmed){
        if(!confirmed) return;
        PZ.request("deleteProfile",[id],function(result){ PZ.toastResult(result,"Perfil borrado"); refresh(); });
      });
    }
  }
  function init(){
    refresh();
    var form=q("#create-profile");
    if(form){
      form.addEventListener("submit",function(event){
        event.preventDefault();
        var input=q("#new-profile-name");
        var name=input.value.trim();
        if(!name){ PZ.toast("Escribe un nombre para el perfil",true); return; }
        PZ.request("createProfile",[name],function(result){
          var data=PZ.toastResult(result,"Perfil creado");
          if(data.ok){ input.value=""; refresh(); }
        });
      });
    }
  }
  PZ.whenBridge(function(){ init(); });
})();
"""


def profiles_html(
    *,
    theme: str = "modern",
    accent: str | None = None,
    data: dict[str, Any],
    version: str,
    profile_name: str,
) -> str:
    content = (
        '<section class="card">'
        '<div class="section-head"><span class="section-icon">'
        f'{_icon("profiles")}</span><div><h2>Perfiles de este equipo</h2>'
        "<p>Cada perfil tiene su propio historial, cookies, marcadores, ajustes y extensiones.</p>"
        "</div></div>"
        '<div id="profile-list" class="profile-grid">Cargando perfiles…</div>'
        "</section>"
        '<section class="card">'
        '<div class="section-head"><span class="section-icon">'
        f'{_icon("plus")}</span><div><h2>Crear un perfil</h2>'
        "<p>Útil para separar trabajo, personal o cuentas distintas. Se abrirá en una instancia nueva.</p>"
        "</div></div>"
        '<form id="create-profile" class="create-profile">'
        '<input id="new-profile-name" type="text" maxlength="48" autocomplete="off" '
        'placeholder="Nombre del perfil (por ejemplo, Trabajo)">'
        '<button class="btn primary" type="submit">Crear perfil</button>'
        "</form></section>"
        '<p class="muted">También puedes arrancar directamente con un perfil: '
        "<code>pedrozilla --profile \"Trabajo\"</code>. El perfil «Personal» conserva "
        "las rutas históricas y no se puede borrar.</p>"
    )
    return _shell(
        "profiles",
        "Perfiles",
        "Identidades separadas en el mismo equipo, al estilo de los perfiles de Firefox.",
        content,
        theme=theme,
        accent=accent,
        extra_css=_PROFILES_CSS,
        script=_PROFILES_JS,
        eyebrow="Pedrozilla " + version,
    )


# ---------------------------------------------------------------------------
# Tienda de extensiones
# ---------------------------------------------------------------------------

_STORE_JS = r"""
(function(){
  var PZ=window.PZ, q=PZ.q, qa=PZ.qa, state=null, busy=null, filter="todos";
  function render(data){
    state=data||{catalog:[],installed:[]};
    var warning=q("#store-warning");
    if(warning){ warning.hidden=!state.incognito; }
    renderInstalled(state.installed||[]);
    renderCatalog();
  }
  function renderInstalled(items){
    var host=q("#installed-list");
    if(!host) return;
    if(!items.length){
      host.innerHTML="<div class=\"muted\">No hay extensiones instaladas en este perfil.</div>";
      return;
    }
    host.innerHTML=items.map(function(ext){
      return "<div class=\"installed-row\"><div><div class=\"extension-name\">"+PZ.esc(ext.name)+
        "</div><div class=\"extension-meta\">"+PZ.esc(ext.error||ext.state||ext.id)+"</div></div>"+
        "<div class=\"profile-actions\" style=\"margin:0\">"+
        "<label class=\"switch\"><input type=\"checkbox\" data-ext-toggle=\""+PZ.esc(ext.id)+"\" "+
        (ext.enabled?"checked":"")+"><span class=\"track\"><span class=\"thumb\"></span></span></label>"+
        "<button class=\"btn danger compact\" data-uninstall=\""+PZ.esc(ext.id)+"\" data-name=\""+PZ.esc(ext.name)+"\">Quitar</button>"+
        "</div></div>";
    }).join("");
    qa("[data-ext-toggle]").forEach(function(input){
      input.addEventListener("change",function(){
        PZ.request("setExtensionEnabled",[input.dataset.extToggle,input.checked],function(result){
          PZ.toastResult(result,"Extensión actualizada");
        });
      });
    });
    qa("[data-uninstall]").forEach(function(button){
      button.addEventListener("click",function(){
        PZ.modal({title:"Quitar extensión",message:"¿Quitar «"+(button.dataset.name||"")+"» del perfil?",ok:"Quitar"}).then(function(confirmed){
          if(!confirmed) return;
          PZ.request("uninstallExtension",[button.dataset.uninstall],function(result){
            PZ.toastResult(result,"Extensión eliminada"); refresh();
          });
        });
      });
    });
  }
  function matches(entry){
    if(filter!=="todos"){
      var tags=(entry.tags||[]).map(function(tag){ return String(tag).toLowerCase(); });
      if(tags.indexOf(filter.toLowerCase())===-1) return false;
    }
    var text=(q("#store-search")&&q("#store-search").value||"").toLowerCase().trim();
    if(!text) return true;
    return (entry.name+" "+(entry.description||"")+" "+(entry.author||"")+" "+(entry.tags||[]).join(" "))
      .toLowerCase().indexOf(text)>=0;
  }
  function renderCatalog(){
    var host=q("#store-grid");
    if(!host||!state) return;
    var catalog=(state.catalog||[]).filter(matches);
    if(!catalog.length){
      host.innerHTML="<div class=\"card muted\">No hay extensiones que coincidan con la búsqueda.</div>";
      return;
    }
    host.innerHTML=catalog.map(function(entry){
      var installed=entry.install;
      var tags=(entry.tags||[]).map(function(tag){ return "<span class=\"badge\">"+PZ.esc(tag)+"</span>"; }).join("");
      var action="";
      if(installed&&installed.installed){
        action="<span class=\"badge\">Instalada</span>";
      }else{
        action="<button class=\"btn primary compact\" data-install=\""+PZ.esc(entry.id)+"\">Instalar</button>";
      }
      return "<article class=\"card store-card\"><div class=\"store-top\"><div class=\"store-icon\">"+
        PZ.esc(entry.glyph||"EX")+"</div><div style=\"min-width:0\"><div class=\"store-name\">"+
        PZ.esc(entry.name)+"</div><div class=\"store-author\">"+PZ.esc(entry.author||entry.repo||"")+
        "</div></div></div><p class=\"store-desc\">"+PZ.esc(entry.description||"")+"</p>"+
        "<div class=\"store-tags\">"+tags+"</div>"+
        "<div class=\"progress\" data-progress=\""+PZ.esc(entry.id)+"\" hidden><span></span></div>"+
        "<div class=\"store-status\" data-status=\""+PZ.esc(entry.id)+"\"></div>"+
        "<div class=\"store-foot\"><span class=\"store-license\">"+PZ.esc(entry.license||"Código abierto")+
        "</span>"+action+"</div></article>";
    }).join("");
    qa("[data-install]").forEach(function(button){
      button.addEventListener("click",function(){ install(button.dataset.install,button); });
    });
  }
  function refresh(){
    PZ.request("getStoreData",[],function(result){ render(PZ.parse(result,{catalog:[],installed:[]})); });
  }
  function install(id,button){
    if(busy){ PZ.toast("Espera a que termine la instalación en curso",true); return; }
    busy=id;
    if(button){ button.disabled=true; button.textContent="Instalando…"; }
    setStatus(id,"Buscando la última versión…");
    PZ.request("installFromStore",[id],function(result){
      var data=PZ.parse(result,{ok:false,message:String(result||"Error")});
      if(!data.ok){ busy=null; setStatus(id,data.message||"No se pudo instalar",true); PZ.toast(data.message||"No se pudo instalar",true); }
    });
  }
  function setStatus(id,message,error){
    var status=q("[data-status=\""+id+"\"]");
    var progress=q("[data-progress=\""+id+"\"]");
    if(status){ status.textContent=message||""; status.style.color=error?"var(--danger)":""; }
    if(progress){
      progress.hidden=!(message&&message!=="Instalada"&&message!=="Instalada y activada");
      if(!progress.hidden&&!error){ var bar=q("span",progress); if(bar){ bar.style.width="12%"; } }
    }
  }
  window.onStoreProgress=function(id,received,total){
    if(id!==busy&&busy!==null) return;
    var progress=q("[data-progress=\""+id+"\"]");
    if(!progress) return;
    progress.hidden=false;
    var bar=q("span",progress);
    if(bar){ bar.style.width=total>0?Math.max(3,Math.min(100,received/total*100))+"%":"35%"; }
    var status=q("[data-status=\""+id+"\"]");
    if(status&&total>0){
      status.textContent="Descargando "+Math.round(received/1024)+" / "+Math.round(total/1024)+" KB";
    }
  };
  window.onStoreState=function(id,status,message){
    if(busy===id&&(status==="done"||status==="error"||status==="cancelled")){ busy=null; }
    setStatus(id,message,status==="error");
    if(status==="done"){ PZ.toast(message||"Extensión instalada"); setTimeout(refresh,250); }
    if(status==="error"){ PZ.toast(message||"No se pudo instalar la extensión",true); setTimeout(refresh,250); }
  };
  window.refreshStore=refresh;
  function init(){
    refresh();
    var search=q("#store-search");
    if(search){ search.addEventListener("input",renderCatalog); }
    qa("[data-chip]").forEach(function(chip){
      chip.addEventListener("click",function(){
        filter=chip.dataset.chip||"todos";
        qa("[data-chip]").forEach(function(other){ other.classList.toggle("active",other===chip); });
        renderCatalog();
      });
    });
    qa("[data-store-action]").forEach(function(button){
      button.addEventListener("click",function(){
        var action=button.dataset.storeAction;
        if(action==="file"){ PZ.request("installFromFile",[],function(result){ PZ.toastResult(result,"Extensión instalada"); refresh(); }); }
        if(action==="folder"){ PZ.request("installFromFolder",[],function(result){ PZ.toastResult(result,"Extensión instalada"); refresh(); }); }
        if(action==="refresh"){ refresh(); PZ.toast("Catálogo actualizado"); }
        if(action==="open-folder"){ PZ.request("openExtensionsFolder"); }
        if(action==="cancel"){ PZ.request("cancelInstall"); }
      });
    });
    PZ.whenBridge(function(bridge){
      bridge.getEnvironment(function(json){
        var env=PZ.parse(json,{});
        var host=q("#store-profile");
        if(host){ host.textContent="Perfil: "+(env.profile_name||"Personal"); }
      });
    });
  }
  PZ.whenBridge(function(){ init(); });
})();
"""


def store_html(
    *,
    theme: str = "modern",
    accent: str | None = None,
    data: dict[str, Any],
    version: str,
    profile_name: str,
    incognito: bool = False,
) -> str:
    chips = ["todos", "Privacidad", "Productividad", "Apariencia", "Seguridad", "Utilidades"]
    chips_html = "".join(
        f'<button class="chip{" active" if index == 0 else ""}" data-chip="{_esc(chip)}">'
        f"{_esc(chip.capitalize() if chip != 'todos' else 'Todos')}</button>"
        for index, chip in enumerate(chips)
    )
    content = (
        '<div id="store-warning" class="warning" hidden>Las extensiones no están '
        "disponibles en ventanas privadas. Abre una ventana normal para instalar y "
        "usar complementos.</div>"
        '<section class="card">'
        '<div class="section-head"><span class="section-icon">'
        f'{_icon("extensions")}</span><div><h2>Instaladas en este perfil</h2>'
        '<p id="store-profile">Perfil: ' + _esc(profile_name) + "</p></div></div>"
        '<div id="installed-list" class="installed-list">Cargando extensiones…</div>'
        '<div class="actions-row">'
        '<button class="btn ghost compact" data-store-action="file">Instalar .zip…</button>'
        '<button class="btn ghost compact" data-store-action="folder">Instalar carpeta…</button>'
        '<button class="btn ghost compact" data-store-action="open-folder">Abrir carpeta</button>'
        "</div></section>"
        '<section class="card">'
        '<div class="section-head"><span class="section-icon">'
        f'{_icon("download")}</span><div><h2>Tienda local de código abierto</h2>'
        "<p>Descarga la última versión publicada en GitHub y la instala como extensión MV3. "
        "Solo se admiten manifiestos v3, igual que en el resto del navegador.</p></div></div>"
        '<div class="store-toolbar">'
        '<div class="search-field" style="min-width:240px">'
        f'{_icon("search", 17)}<input id="store-search" type="search" placeholder="Buscar extensiones…" autocomplete="off"></div>'
        f'<div class="chips">{chips_html}</div>'
        '<button class="btn ghost compact" data-store-action="refresh">Actualizar</button>'
        "</div>"
        '<div id="store-grid" class="store-grid">Cargando catálogo…</div>'
        "</section>"
        '<p class="muted">El catálogo es una selección curada de proyectos open source. '
        "Cada tarjeta enlaza al repositorio original y muestra su licencia. Las descargas "
        "se hacen directamente desde GitHub Releases.</p>"
    )
    return _shell(
        "extensions",
        "Extensiones",
        "Tienda local de complementos open source para el perfil «" + profile_name + "».",
        content,
        theme=theme,
        accent=accent,
        extra_css=_STORE_CSS,
        script=_STORE_JS,
        eyebrow="Pedrozilla " + version,
    )
