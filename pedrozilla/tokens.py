"""Sistema de diseño único de Pedrozilla.

Qt no admite variables CSS en QSS, así que este módulo es la **única fuente de
verdad** de la paleta, el espaciado, los radios y las sombras. Desde aquí se
generan dos salidas:

* ``qss(theme)``: hoja de estilo de los widgets Qt.
* ``css_vars(theme)``: bloque ``:root`` con variables CSS para la página de
  nueva pestaña, el lector y cualquier superficie HTML.

Ningún otro módulo debe contener colores literales. Los valores ``modern``,
``dark``, ``light`` y ``classic`` redefinen todas las claves semánticas.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from string import Template

from PySide6.QtGui import QColor

#: Espaciado permitido (4/8/12/16/24) y radios (6/10/14).
SPACING = {
    "space_1": "4px",
    "space_2": "8px",
    "space_3": "12px",
    "space_4": "16px",
    "space_5": "24px",
}

RADII = {
    "radius_sm": "6px",
    "radius_md": "10px",
    "radius_lg": "14px",
    "radius_pill": "999px",
}

#: Acento por defecto para la página de inicio (identidad Pedrozilla).
DEFAULT_ACCENT = "#ff7a32"


@dataclass(frozen=True)
class ThemeTokens:
    """Tokens semánticos de un tema."""

    name: str
    mode: str

    # Superficies y texto
    bg: str
    surface: str
    surface_elevated: str
    text: str
    text_muted: str
    border: str
    border_strong: str

    # Acento e interacción
    accent: str
    accent_text: str
    accent_soft: str
    hover: str
    selected: str
    selected_text: str
    focus_ring: str

    # Controles
    input_bg: str
    input_border: str
    button_bg: str
    button_hover: str
    button_pressed: str
    button_text: str
    button_default_bg: str
    button_default_text: str
    scrollbar: str
    scrollbar_hover: str

    # Listas y estado
    table_alt: str
    status_bg: str
    status_text: str
    tooltip_bg: str
    tooltip_text: str
    progress_bg: str
    progress_chunk: str
    danger: str

    # Materiales
    glass: str
    glass_border: str
    shadow_color: str
    shadow_blur: int
    shadow_y: int
    on_color_text: str

    # Página de inicio
    wallpaper: str


MODERN = ThemeTokens(
    name="modern",
    mode="light",
    bg="#f3f1ec",
    surface="#f8f6f1",
    surface_elevated="#ffffff",
    text="#1f2328",
    text_muted="#686d76",
    border="#dcd7cd",
    border_strong="#c4beb2",
    accent="#e07a3f",
    accent_text="#1a1208",
    accent_soft="#f6e3d4",
    hover="#ebe7df",
    selected="#f6e3d4",
    selected_text="#1f2328",
    focus_ring="rgba(224,122,63,0.28)",
    input_bg="#ffffff",
    input_border="#d8d2c7",
    button_bg="#ffffff",
    button_hover="#f3efe8",
    button_pressed="#e7e1d7",
    button_text="#1f2328",
    button_default_bg="#e07a3f",
    button_default_text="#ffffff",
    scrollbar="#c9c3b8",
    scrollbar_hover="#aaa398",
    table_alt="#faf8f4",
    status_bg="#f3f1ec",
    status_text="#6b7280",
    tooltip_bg="#25282d",
    tooltip_text="#f7f5f2",
    progress_bg="#e8e2d8",
    progress_chunk="#e07a3f",
    danger="#b4413a",
    glass="rgba(248,246,241,0.74)",
    glass_border="rgba(255,255,255,0.58)",
    shadow_color="rgba(25,30,36,0.18)",
    shadow_blur=28,
    shadow_y=8,
    on_color_text="#202124",
    wallpaper=(
        "radial-gradient(1200px 800px at 18% 8%, #e9efe4 0%, transparent 62%),"
        "radial-gradient(900px 700px at 86% 18%, #f4e6d7 0%, transparent 58%),"
        "linear-gradient(180deg, #dde4da 0%, #c3cdbf 46%, #334d41 100%)"
    ),
)

DARK = ThemeTokens(
    name="dark",
    mode="dark",
    bg="#17191d",
    surface="#1e2126",
    surface_elevated="#262a30",
    text="#e8eaed",
    text_muted="#9aa3ad",
    border="#333840",
    border_strong="#444b55",
    accent="#e58b36",
    accent_text="#1a1208",
    accent_soft="#3a2c1f",
    hover="#2a2f36",
    selected="#3a2c1f",
    selected_text="#f5e9dc",
    focus_ring="rgba(229,139,54,0.32)",
    input_bg="#20242a",
    input_border="#3a4049",
    button_bg="#262a30",
    button_hover="#30353d",
    button_pressed="#3a4049",
    button_text="#e8eaed",
    button_default_bg="#e58b36",
    button_default_text="#1a1208",
    scrollbar="#4b525c",
    scrollbar_hover="#6b7480",
    table_alt="#21252b",
    status_bg="#1a1d22",
    status_text="#9aa3ad",
    tooltip_bg="#f3f1ec",
    tooltip_text="#1f2328",
    progress_bg="#2c3138",
    progress_chunk="#e58b36",
    danger="#f08a84",
    glass="rgba(30,33,38,0.76)",
    glass_border="rgba(255,255,255,0.09)",
    shadow_color="rgba(0,0,0,0.5)",
    shadow_blur=32,
    shadow_y=10,
    on_color_text="#202124",
    wallpaper=(
        "radial-gradient(1100px 760px at 20% 6%, #2b3a33 0%, transparent 60%),"
        "radial-gradient(900px 700px at 86% 22%, #3a2c1f 0%, transparent 55%),"
        "linear-gradient(180deg, #1a211d 0%, #121815 55%, #0b0f0d 100%)"
    ),
)

LIGHT = ThemeTokens(
    name="light",
    mode="light",
    bg="#eef1f5",
    surface="#f6f8fb",
    surface_elevated="#ffffff",
    text="#1b2430",
    text_muted="#64707f",
    border="#d6dde7",
    border_strong="#bcc7d5",
    accent="#2f6fed",
    accent_text="#ffffff",
    accent_soft="#dce8ff",
    hover="#e3e9f2",
    selected="#dce8ff",
    selected_text="#1b2430",
    focus_ring="rgba(47,111,237,0.24)",
    input_bg="#ffffff",
    input_border="#d3dbe6",
    button_bg="#ffffff",
    button_hover="#eef3fa",
    button_pressed="#e1e8f3",
    button_text="#1b2430",
    button_default_bg="#2f6fed",
    button_default_text="#ffffff",
    scrollbar="#c2ccda",
    scrollbar_hover="#9fadbe",
    table_alt="#f8fafc",
    status_bg="#eef1f5",
    status_text="#64707f",
    tooltip_bg="#212a36",
    tooltip_text="#f4f7fb",
    progress_bg="#e2e8f0",
    progress_chunk="#2f6fed",
    danger="#b4413a",
    glass="rgba(246,248,251,0.76)",
    glass_border="rgba(255,255,255,0.62)",
    shadow_color="rgba(24,34,50,0.16)",
    shadow_blur=28,
    shadow_y=8,
    on_color_text="#202124",
    wallpaper=(
        "radial-gradient(1200px 800px at 16% 8%, #e7eefb 0%, transparent 62%),"
        "radial-gradient(900px 700px at 88% 16%, #e2f0f4 0%, transparent 55%),"
        "linear-gradient(180deg, #e4ebf6 0%, #c9d6e6 46%, #40506b 100%)"
    ),
)

CLASSIC = ThemeTokens(
    name="classic",
    mode="light",
    bg="#eceff3",
    surface="#e4e8ee",
    surface_elevated="#ffffff",
    text="#1b1e23",
    text_muted="#5b636e",
    border="#b8c0cb",
    border_strong="#9aa4b1",
    accent="#2f6fb0",
    accent_text="#ffffff",
    accent_soft="#d8e6f5",
    hover="#dde3ea",
    selected="#d8e6f5",
    selected_text="#1b1e23",
    focus_ring="rgba(47,111,176,0.26)",
    input_bg="#ffffff",
    input_border="#aab3bf",
    button_bg="#f7f8fa",
    button_hover="#eef3fa",
    button_pressed="#dfe5ec",
    button_text="#1b1e23",
    button_default_bg="#2f6fb0",
    button_default_text="#ffffff",
    scrollbar="#b8c0cb",
    scrollbar_hover="#98a3b0",
    table_alt="#f6f7f9",
    status_bg="#e4e8ee",
    status_text="#5b636e",
    tooltip_bg="#ffffe1",
    tooltip_text="#1b1e23",
    progress_bg="#ffffff",
    progress_chunk="#2f6fb0",
    danger="#b4413a",
    glass="rgba(236,239,243,0.84)",
    glass_border="rgba(255,255,255,0.66)",
    shadow_color="rgba(30,40,55,0.18)",
    shadow_blur=24,
    shadow_y=6,
    on_color_text="#202124",
    wallpaper=(
        "radial-gradient(1200px 800px at 18% 8%, #eef2f7 0%, transparent 62%),"
        "radial-gradient(900px 700px at 86% 18%, #e6eef5 0%, transparent 55%),"
        "linear-gradient(180deg, #e8edf3 0%, #c8d2dd 46%, #445568 100%)"
    ),
)

THEMES: dict[str, ThemeTokens] = {
    "modern": MODERN,
    "dark": DARK,
    "light": LIGHT,
    "classic": CLASSIC,
}

THEME_NAMES = tuple(THEMES)
REQUIRED_TOKENS = frozenset(field.name for field in fields(ThemeTokens))


def theme_tokens(theme: str | None) -> ThemeTokens:
    """Devuelve los tokens del tema indicado (``modern`` si no existe)."""
    return THEMES.get((theme or "").strip().lower(), MODERN)


def active_theme() -> str:
    """Tema aplicado a la aplicación en este momento."""
    try:
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance()
        value = app.property("pedrozilla_theme") if app is not None else None
    except RuntimeError:
        value = None
    name = str(value or "").strip().lower()
    return name if name in THEMES else "modern"


def qss(theme: str | None) -> str:
    """Genera la hoja QSS del tema a partir de los tokens."""
    tokens = theme_tokens(theme)
    values = asdict(tokens)
    values.update(SPACING)
    values.update(RADII)
    return Template(_QSS_TEMPLATE).safe_substitute(values)


def css_vars(theme: str | None, accent: str | None = None) -> str:
    """Genera un bloque ``:root`` con variables CSS para superficies HTML."""
    tokens = theme_tokens(theme)
    accent = (accent or tokens.accent).strip() or tokens.accent
    accent_soft = tokens.accent_soft
    if accent.lower() != tokens.accent.lower():
        color = QColor(accent)
        if color.isValid():
            accent_soft = (
                f"rgba({color.red()},{color.green()},{color.blue()},0.16)"
            )
    values = {
        "bg": tokens.bg,
        "surface": tokens.surface,
        "surface-elevated": tokens.surface_elevated,
        "text": tokens.text,
        "text-muted": tokens.text_muted,
        "border": tokens.border,
        "border-strong": tokens.border_strong,
        "accent": accent,
        "accent-text": tokens.accent_text,
        "accent-soft": accent_soft,
        "hover": tokens.hover,
        "selected": tokens.selected,
        "selected-text": tokens.selected_text,
        "focus-ring": tokens.focus_ring,
        "glass": tokens.glass,
        "glass-border": tokens.glass_border,
        "shadow-color": tokens.shadow_color,
        "shadow": (
            f"0 {tokens.shadow_y}px {tokens.shadow_blur}px {tokens.shadow_color}"
        ),
        "radius-sm": RADII["radius_sm"],
        "radius-md": RADII["radius_md"],
        "radius-lg": RADII["radius_lg"],
        "radius-pill": RADII["radius_pill"],
        "space-1": SPACING["space_1"],
        "space-2": SPACING["space_2"],
        "space-3": SPACING["space_3"],
        "space-4": SPACING["space_4"],
        "space-5": SPACING["space_5"],
        "wallpaper": tokens.wallpaper,
        "on-color": tokens.on_color_text,
        "danger": tokens.danger,
    }
    return ":root{" + "".join(
        f"--{key}:{value};" for key, value in values.items()
    ) + "}"


def validate() -> list[str]:
    """Comprueba que todos los temas definen todos los tokens."""
    problems: list[str] = []
    for name, tokens in THEMES.items():
        missing = REQUIRED_TOKENS - frozenset(asdict(tokens))
        if missing:
            problems.append(f"{name}: faltan {sorted(missing)}")
        for key, value in asdict(tokens).items():
            if key not in {"shadow_blur", "shadow_y"} and not str(value).strip():
                problems.append(f"{name}: «{key}» está vacío")
    return problems


# La plantilla usa ${token}; así las llaves de QSS no chocan con str.format.
_QSS_TEMPLATE = """
* { outline: none; }
QWidget {
    background: ${bg}; color: ${text}; font-size: 13px;
    font-family: "Segoe UI", "Inter", system-ui, -apple-system, sans-serif;
}
QMainWindow, QDialog { background: ${bg}; }
QToolTip {
    background: ${tooltip_bg}; color: ${tooltip_text};
    border: 1px solid ${border}; border-radius: ${radius_sm}; padding: 5px 9px;
}

/* --- Barra lateral de pestañas --------------------------------------- */
QWidget#TabSidebar {
    background: ${glass}; border: 1px solid ${glass_border};
    border-radius: ${radius_lg};
}
QListWidget#SidebarList {
    background: transparent; border: 0; outline: 0; padding: ${space_1};
}
QListWidget#SidebarList::item {
    background: transparent; border: 0; padding: 0; margin: 0;
}
QToolButton#SidebarButton {
    background: transparent; border: 0; border-radius: ${radius_sm};
    padding: 6px; color: ${text_muted};
}
QToolButton#SidebarButton:hover { background: ${hover}; color: ${text}; }
QToolButton#SidebarButton:pressed { background: ${button_pressed}; }
QToolButton#SidebarButton:checked { background: ${selected}; color: ${text}; }

/* --- Barra superior y tarjeta de contenido --------------------------- */
QToolBar#MainToolBar {
    background: transparent; border: 0; spacing: 6px; padding: 8px 10px;
}
QToolBar#BookmarksBar {
    background: ${glass}; border: 1px solid ${glass_border};
    border-radius: ${radius_md}; padding: 3px 8px; margin: 0 10px 8px 10px;
}
QToolBar::separator { background: ${border}; width: 1px; margin: 4px 6px; }

QFrame#ContentCard {
    background: ${surface}; border: 1px solid ${border};
    border-radius: ${radius_lg};
}
QWidget#ContentHost { background: transparent; }
QTabWidget#MainTabs, QTabWidget#MainTabs::pane {
    background: transparent; border: 0;
}

/* --- Botones de herramientas ----------------------------------------- */
QToolButton {
    background: transparent; border: 1px solid transparent;
    border-radius: ${radius_sm}; padding: 6px 9px; color: ${text};
}
QToolButton:hover { background: ${hover}; border-color: ${border}; }
QToolButton:pressed { background: ${button_pressed}; }
QToolButton:checked {
    background: ${selected}; border-color: ${accent}; color: ${selected_text};
}
QToolButton:disabled { color: ${text_muted}; }
QToolButton#MenuButton {
    background: ${surface_elevated}; border: 1px solid ${border};
    border-radius: ${radius_md}; padding: 7px 10px;
    min-width: 48px; min-height: 38px; color: ${text};
}
QToolButton#MenuButton:hover { background: ${hover}; border-color: ${accent}; }
QToolButton#MenuButton:pressed { background: ${button_pressed}; }
QToolButton#BookmarkButton {
    border-radius: ${radius_sm}; padding: 3px 8px; max-width: 190px;
}
QToolButton#BookmarkButton:hover { background: ${hover}; }

/* --- Campos y formularios -------------------------------------------- */
QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: ${input_bg}; border: 1px solid ${input_border};
    border-radius: ${radius_md}; padding: 7px 12px; color: ${text};
    selection-background-color: ${selected}; selection-color: ${selected_text};
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid ${accent}; background: ${surface_elevated};
}
QLineEdit#Omnibox {
    font-size: 14px; padding: 8px 14px; border-radius: ${radius_pill};
}
QLineEdit#Omnibox:focus {
    border: 1px solid ${accent}; background: ${surface_elevated};
}
QLineEdit#FindInput { border-radius: ${radius_sm}; padding: 5px 9px; }
QComboBox::drop-down { border: 0; width: 20px; }
QComboBox QAbstractItemView {
    background: ${surface_elevated}; border: 1px solid ${border};
    border-radius: ${radius_md}; selection-background-color: ${selected};
    selection-color: ${selected_text};
}
QCheckBox, QRadioButton { spacing: ${space_2}; }

QPushButton {
    background: ${button_bg}; border: 1px solid ${border};
    border-radius: ${radius_md}; padding: 7px 15px; min-width: 72px;
    color: ${button_text};
}
QPushButton:hover { background: ${button_hover}; border-color: ${border_strong}; }
QPushButton:pressed { background: ${button_pressed}; }
QPushButton:default {
    background: ${button_default_bg}; border-color: ${button_default_bg};
    color: ${button_default_text}; font-weight: 600;
}
QPushButton:default:hover { background: ${accent}; }
QPushButton:disabled { color: ${text_muted}; background: ${surface}; }

/* --- Pestañas de diálogos -------------------------------------------- */
QTabWidget::pane { border: 0; }
QTabBar { background: transparent; qproperty-drawBase: 0; }
QTabBar::tab {
    background: ${surface}; color: ${text_muted}; border: 0;
    border-top-left-radius: ${radius_md}; border-top-right-radius: ${radius_md};
    padding: 8px 14px; margin-right: 3px; margin-top: 4px;
    min-width: 100px; max-width: 240px;
}
QTabBar::tab:hover { background: ${hover}; color: ${text}; }
QTabBar::tab:selected { background: ${surface_elevated}; color: ${text}; }
QTabBar::close-button { __CLOSE_BUTTON__ width: 14px; height: 14px; }
QTabBar QToolButton { border: 0; background: transparent; }
QToolButton#NewTabButton {
    background: transparent; border: 1px solid transparent;
    border-radius: ${radius_md}; color: ${text_muted};
    font-size: 18px; font-weight: 500; margin: 3px 5px;
}
QToolButton#NewTabButton:hover { background: ${hover}; color: ${text}; }
QToolButton#NewTabButton:pressed { background: ${button_pressed}; }
QTabWidget#DialogTabs QTabBar::tab {
    min-width: 96px; border-radius: ${radius_md};
    margin-right: 3px; padding: 8px 14px;
}

/* --- Menús ------------------------------------------------------------ */
QMenuBar { background: ${surface}; border-bottom: 1px solid ${border}; }
QMenuBar::item { padding: 6px 12px; background: transparent; border-radius: ${radius_sm}; }
QMenuBar::item:selected { background: ${selected}; color: ${selected_text}; }
QMenu {
    background: ${surface_elevated}; border: 1px solid ${border};
    border-radius: ${radius_md}; padding: 6px;
}
QMenu#PedrozillaMainMenu {
    min-width: 366px; max-height: 580px; padding: 0;
    border-radius: ${radius_lg};
}
QMenu#PedrozillaMainMenu::item { padding: 0; }
QMenu::item { padding: 7px 26px 7px 34px; border-radius: ${radius_sm}; }
QMenu::item:selected { background: ${selected}; color: ${selected_text}; }
QMenu::item:disabled { color: ${text_muted}; }
QMenu::icon { padding-left: 10px; }
QMenu::separator { height: 1px; background: ${border}; margin: 5px 10px; }
QMenu::right-arrow { padding-right: 10px; }

/* --- Tablas, listas y cabeceras --------------------------------------- */
QHeaderView::section {
    background: ${surface}; border: 0; border-right: 1px solid ${border};
    border-bottom: 1px solid ${border}; padding: 7px 9px; font-weight: 600;
}
QTableView, QTreeView, QListView {
    background: ${surface_elevated}; alternate-background-color: ${table_alt};
    border: 1px solid ${border}; border-radius: ${radius_md};
    gridline-color: ${border}; selection-background-color: ${selected};
    selection-color: ${selected_text};
}
QTableView::item:selected, QTreeView::item:selected, QListView::item:selected {
    background: ${selected}; color: ${selected_text};
}

/* --- Progreso, estado y barras ---------------------------------------- */
QProgressBar {
    background: ${progress_bg}; border: 0; border-radius: ${radius_sm};
    text-align: center; height: 8px; color: ${text};
}
QProgressBar::chunk { background: ${progress_chunk}; border-radius: ${radius_sm}; }
QStatusBar { background: ${status_bg}; color: ${status_text}; border-top: 1px solid ${border}; }
QStatusBar::item { border: 0; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical {
    background: ${scrollbar}; border-radius: 5px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: ${scrollbar_hover}; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal {
    background: ${scrollbar}; border-radius: 5px; min-width: 30px;
}
QScrollBar::handle:horizontal:hover { background: ${scrollbar_hover}; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }

/* --- Detalles compartidos --------------------------------------------- */
QLabel#PanelTitle { font-size: 15px; font-weight: 600; }
QLabel#MutedHint { color: ${text_muted}; }
QFrame#DownloadsBar {
    background: ${surface}; border-top: 1px solid ${border};
    border-bottom-left-radius: ${radius_lg}; border-bottom-right-radius: ${radius_lg};
}
QFrame#FindBar {
    background: ${surface}; border-top: 1px solid ${border};
    border-bottom-left-radius: ${radius_lg}; border-bottom-right-radius: ${radius_lg};
}
QWidget#NewTabBadge { background: ${surface_elevated}; border: 1px solid ${border}; border-radius: ${radius_md}; }
"""
