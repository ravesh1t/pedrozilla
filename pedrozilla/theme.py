"""Hoja de estilo de la interfaz, generada desde el sistema de diseño.

Toda la paleta, el espaciado, los radios y las sombras viven en
``pedrozilla.tokens``. Este módulo solo compone la hoja QSS final y añade los
retazos que dependen del tema (el degradado del tema clásico y la barra lateral
de ajustes).
"""

from __future__ import annotations

from functools import lru_cache

from PySide6.QtGui import QColor

from .tokens import RADII, SPACING, css_vars, qss, theme_tokens  # noqa: F401

__all__ = [
    "SETTINGS_SIDEBAR_CSS",
    "css_vars",
    "settings_sidebar_css",
    "stylesheet",
]


def _mix(color: str, other: str, factor: float) -> str:
    """Mezcla dos colores y devuelve un hex; ``factor`` 0..1 hacia ``other``."""
    first = QColor(color)
    second = QColor(other)
    if not first.isValid() or not second.isValid():
        return color
    red = round(first.red() + (second.red() - first.red()) * factor)
    green = round(first.green() + (second.green() - first.green()) * factor)
    blue = round(first.blue() + (second.blue() - first.blue()) * factor)
    return QColor(red, green, blue).name()


def _lighten(color: str, factor: float) -> str:
    return _mix(color, "#ffffff", factor)


def _darken(color: str, factor: float) -> str:
    return _mix(color, "#000000", factor)


def settings_sidebar_css(theme: str | None) -> str:
    """Estilos de la barra lateral de Ajustes, con el acento del tema."""
    tokens = theme_tokens(theme)
    return f"""
QListWidget#SettingsSidebar {{
    background: transparent; border: none; border-right: 1px solid {tokens.border};
    outline: none; font-size: 13px;
}}
QListWidget#SettingsSidebar::item {{
    padding: 9px 12px; margin: {SPACING["space_1"]} {SPACING["space_1"]};
    border-radius: {RADII["radius_md"]};
}}
QListWidget#SettingsSidebar::item:hover {{ background: {tokens.hover}; }}
QListWidget#SettingsSidebar::item:selected {{
    background: {tokens.accent}; color: {tokens.accent_text};
}}
QStackedWidget#DialogPages {{ background: transparent; }}
QLineEdit#SettingsSearch {{
    border: 1px solid {tokens.input_border}; border-radius: 9px; padding: 9px 12px;
}}
"""


def _classic_extras(theme: str | None) -> str:
    """El tema clásico conserva los degradados grises del Firefox 7."""
    if (theme or "").strip().lower() != "classic":
        return ""
    tokens = theme_tokens("classic")
    tab = _lighten(tokens.surface, 0.18)
    tab_deep = _darken(tokens.surface, 0.08)
    selected = _lighten(tokens.surface_elevated, 0.02)
    bar = _lighten(tokens.surface, 0.30)
    bar_deep = _darken(tokens.surface, 0.02)
    return f"""
QWidget#TabStrip {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {bar}, stop:1 {tokens.surface});
    border: 1px solid {tokens.glass_border}; border-radius: {SPACING["space_3"]};
}}
QToolBar#MainToolBar {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {bar}, stop:0.5 {tab}, stop:1 {bar_deep});
    border: 1px solid {tokens.glass_border}; border-radius: {SPACING["space_3"]};
}}
QTabBar::tab {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {tab}, stop:1 {tab_deep});
}}
QTabBar::tab:selected {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {selected}, stop:1 {tokens.surface});
}}
QPushButton {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {bar}, stop:0.5 {tab}, stop:1 {tab_deep});
}}
QStatusBar {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {bar}, stop:1 {tab_deep});
}}
"""


# Compatibilidad: el nombre histórico sigue disponible.
SETTINGS_SIDEBAR_CSS = settings_sidebar_css("modern")


@lru_cache(maxsize=8)
def stylesheet(theme: str, close_icon: str = "") -> str:
    """Devuelve la hoja de estilo del tema indicado.

    ``close_icon`` es la ruta del icono «X» de las pestañas que se inyecta en
    ``QTabBar::close-button``; si no se indica, las pestañas no muestran botón.
    """
    name = (theme or "").strip().lower()
    css = qss(name)
    if close_icon:
        # Qt espera separadores "/" también en Windows.
        css = css.replace(
            "__CLOSE_BUTTON__", f"image: url({close_icon.replace(chr(92), '/')});"
        )
    else:
        css = css.replace("__CLOSE_BUTTON__", "image: none;")
    return css + settings_sidebar_css(name) + _classic_extras(name)
