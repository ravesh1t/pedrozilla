"""Recursos de marca compartidos por la interfaz Qt y las páginas HTML.

El logotipo oficial vive en ``logo.svg`` y se incrusta como ``data:`` en las
páginas internas y en la nueva pestaña, sin depender de rutas del sistema de
archivos. ``logo.png`` y ``pedrozilla.ico`` son las versiones rasterizadas para
ventanas, empaquetado e instaladores.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

_LOGO_SVG = Path(__file__).with_name("logo.svg")
_LOGO_FILE = Path(__file__).with_name("logo.png")
_ICON_FILE = Path(__file__).with_name("pedrozilla.ico")


@lru_cache(maxsize=1)
def logo_data_uri() -> str:
    """Devuelve el logotipo oficial como URI de datos, listo para ``<img>``."""
    for path, mime in (
        (_LOGO_SVG, "image/svg+xml"),
        (_LOGO_FILE, "image/png"),
        (_ICON_FILE, "image/x-icon"),
    ):
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if data:
            encoded = base64.b64encode(data).decode("ascii")
            return f"data:{mime};base64,{encoded}"
    return ""
