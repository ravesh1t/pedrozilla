#!/usr/bin/env python3
"""Punto de entrada de Pedrozilla.

Uso:
    python3 -m pedrozilla [opciones] [URL ...]

Opciones:
    --incognito       abre una ventana privada
    --profile PERFIL  abre con un perfil concreto (id o nombre)
    --debug           muestra los mensajes de la consola JavaScript
"""

from __future__ import annotations

import argparse
import sys

from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication

from . import __version__
from .browser import BrowserContext, apply_theme, brand_icon
from .profiles import ProfileStore, activate
from .storage import Bookmarks, History, Settings


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pedrozilla",
        description="Navegador de escritorio basado en Chromium (Qt WebEngine).",
    )
    parser.add_argument("urls", nargs="*", help="URLs o búsquedas a abrir al arrancar")
    parser.add_argument("--incognito", "-i", action="store_true", help="abrir una ventana privada")
    parser.add_argument(
        "--profile",
        metavar="PERFIL",
        help="abrir con un perfil concreto (id o nombre)",
    )
    parser.add_argument("--debug", action="store_true", help="mostrar la consola JavaScript")
    parser.add_argument("--version", action="version", version=f"Pedrozilla {__version__}")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(list(sys.argv[1:] if argv is None else argv))

    # Debe fijarse antes de crear QApplication para que WebEngine comparta el contexto GL.
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    QGuiApplication.setApplicationName("Pedrozilla")
    QGuiApplication.setApplicationDisplayName("Pedrozilla")
    QGuiApplication.setOrganizationName("Pedrozilla")
    QGuiApplication.setApplicationVersion(__version__)
    # Asocia la ventana con pedrozilla.desktop para que el escritorio use su icono.
    QGuiApplication.setDesktopFileName("pedrozilla")

    app = QApplication([sys.argv[0]] if argv is None else [sys.argv[0], *argv])
    app.setWindowIcon(brand_icon(128))
    app.setApplicationName("Pedrozilla")
    app.setQuitOnLastWindowClosed(True)

    # Registro de perfiles: cada uno guarda sus datos de navegación (historial,
    # marcadores, sesión, cookies, caché y extensiones). Los ajustes son
    # comunes y se leen de la carpeta raíz, así que el tema y el resto de
    # preferencias no cambian al abrir otro perfil ni al reiniciar.
    profiles = ProfileStore()
    profile = profiles.resolve(args.profile) if args.profile else None
    if args.profile and profile is None:
        print(
            f"[pedrozilla] no existe el perfil «{args.profile}»; se abre el predeterminado.",
            file=sys.stderr,
        )
    profile = profile or profiles.default()
    activate(profile)
    profiles.touch(str(profile.get("id")))

    settings = Settings(app)
    history = History(app)
    bookmarks = Bookmarks(app)

    # El historial se guarda con retardo; al salir, no se pierde lo pendiente.
    app.aboutToQuit.connect(history.flush)

    apply_theme(app, settings.get("theme", "modern"))

    context = BrowserContext(
        settings,
        history,
        bookmarks,
        profile_id=str(profile.get("id")),
        profile_name=str(profile.get("name") or profile.get("id")),
    )
    context.build_persistent_profile()

    urls = [url for url in args.urls if url]
    if args.incognito:
        context.open_window(incognito=True, urls=urls, debug=bool(args.debug))
    else:
        context.open_window(urls=urls, debug=bool(args.debug))

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
