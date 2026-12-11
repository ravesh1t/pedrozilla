"""Carga el cliente JavaScript de QWebChannel para las páginas locales.

Las páginas internas (nueva pestaña, ajustes, perfiles y tienda) se generan
como HTML y se cargan con ``setHtml``. Para hablar con Python necesitan el
cliente de Qt WebChannel embebido: así funcionan sin conexión y también en
builds congelados con PyInstaller.
"""

from __future__ import annotations

import sys
from pathlib import Path


def load_qwebchannel_js() -> str:
    """Devuelve el contenido de ``qwebchannel.js`` o una cadena vacía."""
    if getattr(sys, "frozen", False):
        meipass = Path(sys._MEIPASS)
        candidates = [
            meipass / "pedrozilla" / "data" / "qwebchannel.js",
            meipass / "pedrozilla" / "qwebchannel.js",
            meipass / "data" / "qwebchannel.js",
            meipass / "qwebchannel.js",
        ]
        for path in candidates:
            if path.exists():
                return path.read_text(encoding="utf-8")

    candidates = [
        Path(__file__).with_name("data") / "qwebchannel.js",
        Path(__file__).parent / "data" / "qwebchannel.js",
    ]
    for path in candidates:
        if path.exists():
            return path.read_text(encoding="utf-8")

    try:
        import importlib.resources as res

        resource = res.files("pedrozilla").joinpath("data", "qwebchannel.js")
        if resource.is_file():
            return resource.read_text(encoding="utf-8")
    except Exception:
        pass
    return ""


#: Cliente JS de Qt WebChannel (LGPL-3.0, Qt Company), embebido sin conexión.
QWEBCHANNEL_JS = load_qwebchannel_js()
