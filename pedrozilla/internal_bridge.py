"""Puente entre las páginas internas (HTML) y el navegador.

Las páginas de ajustes, perfiles y tienda se cargan con ``setHtml`` y hablan
con Python mediante un ``QWebChannel`` propio. Cada pestaña interna recibe una
instancia de :class:`InternalBridge`; los slots devuelven JSON en texto para
que el JavaScript no dependa de conversiones implícitas de Qt.
"""

from __future__ import annotations

import json
from typing import Any

from PySide6.QtCore import QObject, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QFileDialog

from . import __version__
from .extensions import ext_id, ext_is_enabled, ext_name
from .internal_pages import PAGE_URLS, kind_for_url, settings_values
from .profiles import DEFAULT_PROFILE_ID, ProfileStore, current
from .storage import DEFAULT_SETTINGS, config_dir, data_dir, root_config_dir
from .store import (
    public_catalog,
    validate_extension_folder,
    validate_extension_zip,
)
from .tokens import css_vars
from .utils import is_web_url

#: Claves que obligan a recargar las páginas abiertas al cambiar.
_RELOAD_KEYS = {"javascript", "user_agent", "privacy_referrer_policy"}
_APPEARANCE_KEYS = {"theme", "accent"}


def _dump(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False)


class InternalBridge(QObject):
    """API que consumen ``pedrozilla://settings`` y compañía."""

    storeProgress = Signal(str, int, int)
    storeState = Signal(str, str, str)
    extensionsChanged = Signal()

    def __init__(self, context, window, view, parent: QObject | None = None) -> None:
        super().__init__(parent or view)
        self.context = context
        self.window = window
        self.view = view
        self.profiles: ProfileStore = context.profile_store
        bridge = context.extensions
        store = context.store
        if bridge is not None:
            bridge.changed.connect(self.extensionsChanged.emit)
        if store is not None:
            store.progress.connect(self.storeProgress.emit)
            store.state.connect(self.storeState.emit)
            store.changed.connect(self.extensionsChanged.emit)

    # -- ajustes -------------------------------------------------------------
    @Slot(result=str)
    def getSettings(self) -> str:  # noqa: N802 (nombre usado por el JS)
        return _dump(settings_values(self.window.settings))

    @Slot(str, str, result=str)
    def setSetting(self, key: str, value_json: str) -> str:  # noqa: N802
        if key not in DEFAULT_SETTINGS:
            return _dump({"ok": False, "message": "Ese ajuste no existe."})
        try:
            value = json.loads(value_json)
        except ValueError:
            return _dump({"ok": False, "message": "Valor no válido."})
        default = DEFAULT_SETTINGS.get(key)
        try:
            if isinstance(default, bool):
                value = bool(value)
            elif isinstance(default, float):
                value = float(value)
            elif isinstance(default, int) and not isinstance(default, bool):
                value = int(float(value))
            elif isinstance(default, str):
                value = "" if value is None else str(value)
        except (TypeError, ValueError):
            return _dump({"ok": False, "message": "Valor no válido para ese ajuste."})
        self.window.settings.set(key, value)
        self.window.apply_settings(reload_needed=key in _RELOAD_KEYS)
        if key in _APPEARANCE_KEYS:
            self.window.refresh_internal_theme()
        return _dump({"ok": True, "message": "Ajuste guardado"})

    @Slot(result=str)
    def resetSettings(self) -> str:  # noqa: N802
        self.window.settings.reset()
        self.window.apply_settings(reload_needed=True)
        self.window.refresh_internal_theme()
        return _dump({"ok": True, "message": "Ajustes restablecidos"})

    @Slot(result=str)
    def getEnvironment(self) -> str:  # noqa: N802
        profile = current()
        return _dump(
            {
                "version": __version__,
                "engine": f"Chromium {self.context.chromium_version} (Qt WebEngine)",
                "profile_id": profile.get("id", DEFAULT_PROFILE_ID),
                "profile_name": self.context.profile_name,
                "config": str(config_dir()),
                "data": str(data_dir()),
                "settings": str(root_config_dir()),
                "homepage": "https://github.com/ravesh1t/pedrozilla",
                "incognito": bool(self.window.incognito),
                "theme": self.window.settings.get("theme", "modern"),
                "accent": self.window.settings.get("accent", ""),
            }
        )

    @Slot(result=str)
    def getThemeCss(self) -> str:  # noqa: N802
        return css_vars(
            self.window.settings.get("theme", "modern"),
            self.window.settings.get("accent"),
        )

    # -- perfiles ------------------------------------------------------------
    @Slot(result=str)
    def getProfiles(self) -> str:  # noqa: N802
        return _dump(self.profiles.as_dict(self.context.profile_id))

    @Slot(str, result=str)
    def createProfile(self, name: str) -> str:  # noqa: N802
        try:
            profile = self.profiles.create(name)
        except ValueError as exc:
            return _dump({"ok": False, "message": str(exc)})
        return _dump(
            {
                "ok": True,
                "message": f"Perfil «{profile.get('name')}» creado. Ábrelo para usarlo.",
                "profile": profile,
            }
        )

    @Slot(str, str, result=str)
    def renameProfile(self, profile_id: str, name: str) -> str:  # noqa: N802
        try:
            profile = self.profiles.rename(profile_id, name)
        except (KeyError, ValueError) as exc:
            return _dump({"ok": False, "message": str(exc)})
        if profile_id == self.context.profile_id:
            self.context.profile_name = str(profile.get("name"))
        return _dump({"ok": True, "message": "Perfil renombrado", "profile": profile})

    @Slot(str, result=str)
    def deleteProfile(self, profile_id: str) -> str:  # noqa: N802
        try:
            self.profiles.delete(profile_id, current_id=self.context.profile_id)
        except (KeyError, ValueError) as exc:
            return _dump({"ok": False, "message": str(exc)})
        return _dump({"ok": True, "message": "Perfil borrado"})

    @Slot(str, result=str)
    def setDefaultProfile(self, profile_id: str) -> str:  # noqa: N802
        try:
            self.profiles.set_default(profile_id)
        except KeyError as exc:
            return _dump({"ok": False, "message": str(exc)})
        return _dump(
            {"ok": True, "message": "Ese perfil se abrirá al iniciar Pedrozilla."}
        )

    @Slot(str, result=str)
    def launchProfile(self, profile_id: str) -> str:  # noqa: N802
        if profile_id == self.context.profile_id:
            return _dump(
                {
                    "ok": False,
                    "message": "Ese perfil ya está abierto en esta ventana.",
                }
            )
        if not self.profiles.launch(profile_id):
            return _dump(
                {"ok": False, "message": "No se pudo abrir una instancia nueva."}
            )
        return _dump({"ok": True, "message": "Abriendo el perfil en una ventana nueva…"})

    # -- extensiones ---------------------------------------------------------
    @Slot(result=str)
    def getInstalledExtensions(self) -> str:  # noqa: N802
        if self.window.incognito:
            return _dump({"extensions": [], "incognito": True})
        store = self.context.store
        items = store.installed() if store is not None else []
        return _dump({"extensions": items})

    @Slot(str, bool, result=str)
    def setExtensionEnabled(self, extension_id: str, enabled: bool) -> str:  # noqa: N802
        if self.window.incognito:
            return _dump(
                {"ok": False, "message": "Las extensiones no están disponibles en ventanas privadas."}
            )
        bridge = self.context.extensions
        if bridge is None:
            return _dump(
                {"ok": False, "message": "Las extensiones no están disponibles aquí."}
            )
        info = bridge.find(extension_id)
        if info is None:
            return _dump({"ok": False, "message": "La extensión ya no existe."})
        bridge.set_enabled(info, bool(enabled))
        return _dump(
            {
                "ok": True,
                "message": f"«{ext_name(info)}» {'activada' if enabled else 'desactivada'}",
            }
        )

    @Slot(str, result=str)
    def uninstallExtension(self, extension_id: str) -> str:  # noqa: N802
        if self.window.incognito:
            return _dump(
                {"ok": False, "message": "Las extensiones no están disponibles en ventanas privadas."}
            )
        bridge = self.context.extensions
        if bridge is None:
            return _dump(
                {"ok": False, "message": "Las extensiones no están disponibles aquí."}
            )
        info = bridge.find(extension_id)
        if info is None:
            return _dump({"ok": False, "message": "La extensión ya no existe."})
        bridge.forget(info)
        bridge.manager.uninstallExtension(info)
        return _dump(
            {"ok": True, "message": f"«{ext_name(info)}» se quitará del perfil."}
        )

    @Slot(result=str)
    def getStoreData(self) -> str:  # noqa: N802
        if self.window.incognito:
            catalog = [
                {**entry, "install": {"installed": False}} for entry in public_catalog()
            ]
            return _dump({"catalog": catalog, "installed": [], "incognito": True})
        store = self.context.store
        if store is None:
            return _dump({"catalog": [], "installed": [], "incognito": True})
        data = store.data()
        data["incognito"] = bool(self.window.incognito)
        return _dump(data)

    @Slot(str, result=str)
    def installFromStore(self, entry_id: str) -> str:  # noqa: N802
        if self.window.incognito:
            return _dump(
                {
                    "ok": False,
                    "message": "Abre una ventana normal para instalar extensiones.",
                }
            )
        store = self.context.store
        if store is None:
            return _dump(
                {
                    "ok": False,
                    "message": "Abre una ventana normal para instalar extensiones.",
                }
            )
        ok, message = store.install(entry_id)
        return _dump({"ok": ok, "message": message})

    @Slot(result=str)
    def installFromFile(self) -> str:  # noqa: N802
        if self.window.incognito:
            return _dump(
                {"ok": False, "message": "Las extensiones no están disponibles en ventanas privadas."}
            )
        store = self.context.store
        if store is None:
            return _dump({"ok": False, "message": "Las extensiones no están disponibles aquí."})
        filename, _ = QFileDialog.getOpenFileName(
            self.window,
            "Selecciona la extensión (ZIP con manifest.json en la raíz)",
            "",
            "Extensiones (*.zip)",
        )
        if not filename:
            return _dump({"ok": False, "message": "Instalación cancelada."})
        ok, message = validate_extension_zip(filename)
        if not ok:
            return _dump({"ok": False, "message": message})
        store.manager.installExtension(filename)
        return _dump({"ok": True, "message": "Instalando la extensión…"})

    @Slot(result=str)
    def installFromFolder(self) -> str:  # noqa: N802
        if self.window.incognito:
            return _dump(
                {"ok": False, "message": "Las extensiones no están disponibles en ventanas privadas."}
            )
        store = self.context.store
        if store is None:
            return _dump({"ok": False, "message": "Las extensiones no están disponibles aquí."})
        folder = QFileDialog.getExistingDirectory(
            self.window, "Selecciona la carpeta de la extensión (con manifest.json)"
        )
        if not folder:
            return _dump({"ok": False, "message": "Instalación cancelada."})
        ok, message = validate_extension_folder(folder)
        if not ok:
            return _dump({"ok": False, "message": message})
        store.manager.installExtension(folder)
        return _dump({"ok": True, "message": "Instalando la extensión…"})

    @Slot()
    def openExtensionsFolder(self) -> None:  # noqa: N802
        if self.window.incognito:
            return
        store = self.context.store
        if store is None:
            return
        path = store.manager.installPath()
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    @Slot()
    def cancelInstall(self) -> None:  # noqa: N802
        store = self.context.store
        if store is not None:
            store.cancel()

    # -- acciones del navegador ---------------------------------------------
    @Slot()
    def openDownloadsFolder(self) -> None:  # noqa: N802
        self.window.open_downloads_folder()

    @Slot(result=str)
    def pickDownloadDir(self) -> str:  # noqa: N802
        folder = QFileDialog.getExistingDirectory(
            self.window, "Selecciona la carpeta de descargas"
        )
        if not folder:
            return _dump({"ok": False})
        return _dump({"ok": True, "path": folder})

    @Slot()
    def clearBrowsingData(self) -> None:  # noqa: N802
        self.window.clear_browsing_data(confirm=False)

    @Slot(str)
    def openPage(self, target: str) -> None:  # noqa: N802
        kind = kind_for_url(target) or str(target or "").strip().lower()
        if kind in PAGE_URLS:
            self.window.load_internal_page(self.view, kind)

    @Slot()
    def openNewTab(self) -> None:  # noqa: N802
        self.window.new_tab(focus=False)

    @Slot()
    def reloadInternalPages(self) -> None:  # noqa: N802
        self.window.refresh_internal_pages()

    @Slot(str, result=str)
    def visit(self, url: str) -> str:  # noqa: N802
        """Abre un enlace web normal desde una página interna."""
        if is_web_url(url):
            self.window.open_url(url, new_tab=True)
        return _dump({"ok": True})

    # -- utilidades ----------------------------------------------------------
    @Slot(result=str)
    def installedIds(self) -> str:  # noqa: N802
        store = self.context.store
        if store is None:
            return _dump([])
        return _dump([ext_id(info) for info in store.installed()])

    def is_enabled(self, extension_id: str) -> bool:
        bridge = self.context.extensions
        if bridge is None:
            return False
        info = bridge.find(extension_id)
        return bool(info is not None and ext_is_enabled(info))
