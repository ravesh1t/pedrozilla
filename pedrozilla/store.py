"""Tienda local de extensiones open source (Manifest V3).

El catálogo está curado y vive en el código: no hay servidor propio ni
telemetría. Para cada extensión se consulta la última release pública en
GitHub, se elige el ZIP de Chrome/Chromium y se valida su ``manifest.json``
antes de instalarlo con ``QWebEngineExtensionManager``.

La descarga es asíncrona (``QNetworkAccessManager``) para no bloquear la
interfaz. Los ZIP se guardan temporalmente en ``<datos>/store-cache`` con el
id de la entrada como nombre: Qt deriva la carpeta instalada del nombre del
archivo (``<id>_<sufijo>``), lo que permite saber qué extensión del catálogo
está ya instalada sin depender de IDs que cambian entre versiones.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from .extensions import (
    ext_error,
    ext_id,
    ext_is_enabled,
    ext_is_installed,
    ext_name,
    ext_path,
)
from .storage import data_dir

USER_AGENT = "Pedrozilla/1.3 (extension store; +https://github.com/ravesh1t/pedrozilla)"
API_URL = "https://api.github.com/repos/{repo}/releases/latest"

#: Catálogo curado. ``asset`` son fragmentos que debe contener el nombre del
#: ZIP (en minúsculas) y ``exclude`` los que lo descartan. ``fallback`` apunta
#: a la última release verificada por si la API de GitHub no responde.
CATALOG: list[dict[str, Any]] = [
    {
        "id": "ublock-lite",
        "name": "uBlock Origin Lite",
        "author": "Raymond Hill",
        "repo": "uBlockOrigin/uBOL-home",
        "license": "GPL-3.0",
        "glyph": "uB",
        "tags": ["Privacidad", "Productividad"],
        "description": (
            "Bloqueador de anuncios y rastreadores sin permisos amplios. "
            "Filtrado declarativo compatible con Manifest V3."
        ),
        "asset": ["chromium"],
        "exclude": ["edge", "firefox", "safari", "xpi"],
        "fallback": (
            "https://github.com/uBlockOrigin/uBOL-home/releases/download/"
            "2026.1210.1510/uBOLite_2026.1210.1510.chromium.zip"
        ),
    },
    {
        "id": "darkreader",
        "name": "Dark Reader",
        "author": "Alexander Shutau",
        "repo": "darkreader/darkreader",
        "license": "MIT",
        "glyph": "DR",
        "tags": ["Apariencia", "Utilidades"],
        "description": (
            "Modo oscuro para cualquier sitio web, con ajustes de brillo, "
            "contraste y fuentes por página."
        ),
        "asset": ["darkreader", "chrome", "mv3"],
        "exclude": ["firefox", "thunderbird", "xpi"],
        "fallback": (
            "https://github.com/darkreader/darkreader/releases/download/"
            "v4.9.137/darkreader-chrome-mv3.zip"
        ),
    },
    {
        "id": "sponsorblock",
        "name": "SponsorBlock",
        "author": "Ajay Ramachandran",
        "repo": "ajayyy/SponsorBlock",
        "license": "GPL-3.0",
        "glyph": "SB",
        "tags": ["Productividad", "Utilidades"],
        "description": (
            "Salta automáticamente los patrocinios y otras secciones "
            "marcadas por la comunidad en vídeos de YouTube."
        ),
        "asset": ["chrome"],
        "exclude": ["beta", "edge", "firefox", "safari", "source", "crx"],
        "fallback": (
            "https://github.com/ajayyy/SponsorBlock/releases/download/"
            "6.1.7/ChromeExtension.zip"
        ),
    },
    {
        "id": "web-archives",
        "name": "Web Archives",
        "author": "dessant",
        "repo": "dessant/web-archives",
        "license": "GPL-3.0",
        "glyph": "WA",
        "tags": ["Utilidades"],
        "description": (
            "Consulta versiones archivadas y en caché de la página actual en "
            "varios servicios desde un solo menú."
        ),
        "asset": ["chrome"],
        "exclude": ["edge", "firefox", "opera", "crx"],
        "fallback": (
            "https://github.com/dessant/web-archives/releases/download/"
            "v7.3.3/web_archives-7.3.3-chrome.zip"
        ),
    },
    {
        "id": "search-by-image",
        "name": "Search by Image",
        "author": "dessant",
        "repo": "dessant/search-by-image",
        "license": "GPL-3.0",
        "glyph": "SI",
        "tags": ["Utilidades"],
        "description": (
            "Búsqueda inversa de imágenes con el botón derecho: Google, Bing, "
            "Yandex, TinEye y más."
        ),
        "asset": ["chrome"],
        "exclude": ["edge", "firefox", "opera", "crx"],
        "fallback": (
            "https://github.com/dessant/search-by-image/releases/download/"
            "v8.5.4/search_by_image-8.5.4-chrome.zip"
        ),
    },
    {
        "id": "keepassxc-browser",
        "name": "KeePassXC-Browser",
        "author": "KeePassXC Team",
        "repo": "keepassxreboot/keepassxc-browser",
        "license": "GPL-3.0",
        "glyph": "KP",
        "tags": ["Seguridad"],
        "description": (
            "Integra el gestor de contraseñas local KeePassXC con el "
            "navegador. Tus credenciales nunca salen del equipo."
        ),
        "asset": ["chromium"],
        "exclude": ["firefox", "crx"],
        "fallback": (
            "https://github.com/keepassxreboot/keepassxc-browser/releases/download/"
            "1.10.4.1/keepassxc-browser_1.10.4.1_chromium.zip"
        ),
    },
    {
        "id": "stylus",
        "name": "Stylus",
        "author": "Stylus Team",
        "repo": "openstyles/stylus",
        "license": "GPL-3.0",
        "glyph": "St",
        "tags": ["Apariencia", "Utilidades"],
        "description": (
            "Gestor de estilos de usuario: cambia el aspecto de cualquier "
            "sitio con CSS propio o de la comunidad."
        ),
        "asset": ["chrome", "mv3"],
        "exclude": ["mv2", "firefox"],
        "fallback": (
            "https://github.com/openstyles/stylus/releases/download/"
            "v2.4.19/stylus-chrome-mv3-v2.4.19-id.zip"
        ),
    },
    {
        "id": "violentmonkey",
        "name": "Violentmonkey",
        "author": "Violentmonkey Team",
        "repo": "violentmonkey/violentmonkey",
        "license": "MIT",
        "glyph": "VM",
        "tags": ["Utilidades", "Productividad"],
        "description": (
            "Ejecuta userscripts de la comunidad para automatizar sitios y "
            "añadir funciones que el navegador no trae."
        ),
        "asset": ["mv3"],
        "exclude": ["mv2", "crx", "webext"],
        "fallback": (
            "https://github.com/violentmonkey/violentmonkey/releases/download/"
            "v2.50.0/Violentmonkey-mv3-v2.50.0.zip"
        ),
    },
    {
        "id": "idontcarecookies",
        "name": "I Still Don't Care About Cookies",
        "author": "OhMyGuus",
        "repo": "OhMyGuus/I-Still-Dont-Care-About-Cookies",
        "license": "GPL-3.0",
        "glyph": "IC",
        "tags": ["Privacidad", "Utilidades"],
        "description": (
            "Cierra automáticamente los avisos de cookies sin aceptar "
            "consentimientos innecesarios."
        ),
        "asset": ["chrome"],
        "exclude": ["firefox", "crx"],
        "fallback": (
            "https://github.com/OhMyGuus/I-Still-Dont-Care-About-Cookies/releases/"
            "download/v1.1.9/ISDCAC-chrome-source.zip"
        ),
    },
    {
        "id": "bitwarden",
        "name": "Bitwarden",
        "author": "Bitwarden Inc.",
        "repo": "bitwarden/clients",
        "license": "GPL-3.0",
        "glyph": "BW",
        "tags": ["Seguridad", "Productividad"],
        "description": (
            "Gestor de contraseñas de código abierto con sincronización "
            "opcional y relleno automático de credenciales."
        ),
        "asset": ["oss-dist-chrome"],
        "exclude": ["firefox", "edge", "opera", "source", "crx"],
        "fallback": (
            "https://github.com/bitwarden/clients/releases/download/"
            "browser-v2026.11.1/oss-dist-chrome-2026.11.1.zip"
        ),
    },
    {
        "id": "buster",
        "name": "Buster: Captcha Solver for Humans",
        "author": "dessant",
        "repo": "dessant/buster",
        "license": "GPL-3.0",
        "glyph": "Bu",
        "tags": ["Utilidades"],
        "description": (
            "Ayuda a resolver captchas de audio con un clic y sin depender de "
            "servicios externos."
        ),
        "asset": ["chrome"],
        "exclude": ["edge", "firefox", "opera", "crx"],
        "fallback": (
            "https://github.com/dessant/buster/releases/download/"
            "v3.4.2/buster_captcha_solver_for_humans-3.4.2-chrome.zip"
        ),
    },
]

_BY_ID = {entry["id"]: entry for entry in CATALOG}


def catalog_entry(entry_id: str) -> dict[str, Any] | None:
    entry = _BY_ID.get(entry_id)
    return dict(entry) if entry else None


def public_catalog() -> list[dict[str, Any]]:
    """Catálogo sin los detalles internos de selección de assets."""
    keys = ("id", "name", "author", "repo", "license", "glyph", "tags", "description")
    return [{key: entry.get(key) for key in keys} for entry in CATALOG]


def choose_asset(entry: dict[str, Any], assets: list[dict[str, Any]]) -> str:
    """Elige el ZIP de Chromium de una release de GitHub."""
    wanted = [token.lower() for token in entry.get("asset", [])]
    excluded = [token.lower() for token in entry.get("exclude", [])]
    candidates: list[tuple[int, str]] = []
    for asset in assets:
        name = str(asset.get("name") or "")
        lowered = name.lower()
        if not lowered.endswith(".zip"):
            continue
        if any(token in lowered for token in excluded):
            continue
        if all(token in lowered for token in wanted):
            candidates.append((len(name), str(asset.get("browser_download_url") or "")))
    if candidates:
        # Un nombre más corto suele ser el paquete estable (sin «beta»,
        # «source» ni variantes); el filtro de exclusión ya quitó el ruido.
        candidates.sort(key=lambda item: item[0])
        return candidates[0][1]

    # Sin coincidencia exacta: cualquier ZIP que no sea de otro navegador.
    for asset in assets:
        name = str(asset.get("name") or "")
        lowered = name.lower()
        if not lowered.endswith(".zip"):
            continue
        if any(token in lowered for token in excluded):
            continue
        return str(asset.get("browser_download_url") or "")
    return str(entry.get("fallback") or "")


def validate_manifest_bytes(data: bytes) -> tuple[bool, str]:
    """Comprueba que un manifiesto sea JSON válido de Manifest V3."""
    if not data:
        return False, "El manifiesto está vacío."
    try:
        manifest = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return False, "manifest.json no es JSON válido."
    if not isinstance(manifest, dict):
        return False, "manifest.json no contiene un objeto."
    version = manifest.get("manifest_version")
    if version not in (3, "3"):
        return False, "Solo se admiten extensiones con manifest_version 3."
    if not manifest.get("name") or not manifest.get("version"):
        return False, "El manifiesto no declara name y version."
    return True, ""


def validate_extension_zip(path: str | Path) -> tuple[bool, str]:
    """Valida un ZIP antes de entregarlo al gestor de Qt."""
    archive = Path(path)
    if not archive.is_file():
        return False, "No se encontró el archivo descargado."
    try:
        with zipfile.ZipFile(archive) as bundle:
            names = set(bundle.namelist())
            if "manifest.json" not in names:
                return False, (
                    "El ZIP no tiene manifest.json en la raíz; "
                    "no parece una extensión de Chromium."
                )
            info = bundle.getinfo("manifest.json")
            if info.file_size > 2 * 1024 * 1024:
                return False, "El manifiesto es demasiado grande."
            data = bundle.read("manifest.json")
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        return False, f"No se pudo leer el ZIP: {exc}"
    return validate_manifest_bytes(data)


def validate_extension_folder(path: str | Path) -> tuple[bool, str]:
    manifest = Path(path) / "manifest.json"
    try:
        data = manifest.read_bytes()
    except OSError:
        return False, "La carpeta no contiene manifest.json."
    return validate_manifest_bytes(data)


class ExtensionStore(QObject):
    """Descarga, valida e instala extensiones del catálogo."""

    progress = Signal(str, int, int)  # id, bytes recibidos, bytes totales
    state = Signal(str, str, str)  # id, estado, mensaje
    changed = Signal()

    def __init__(self, manager: Any, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.manager = manager
        self._network = QNetworkAccessManager(self)
        self._busy: str | None = None
        self._reply = None
        self._stage = ""
        self._target: Path | None = None
        # La descarga de un ZIP se borra un poco después de instalarla: Qt
        # necesita leerla durante installExtension(), que es asíncrono.
        manager.installFinished.connect(self._on_install_finished)
        manager.uninstallFinished.connect(lambda _info: self.changed.emit())

    # -- estado --------------------------------------------------------------
    @property
    def busy(self) -> str | None:
        return self._busy

    def cache_dir(self) -> Path:
        path = data_dir() / "store-cache"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def installed(self) -> list[dict[str, Any]]:
        """Extensiones instaladas, con su entrada del catálogo si la hay."""
        items: list[dict[str, Any]] = []
        for info in self.manager.extensions():
            if not ext_is_installed(info):
                continue
            path = Path(ext_path(info))
            folder = path.name
            catalog_id = ""
            for entry in CATALOG:
                entry_id = str(entry["id"])
                if folder == entry_id or folder.startswith(entry_id + "_"):
                    catalog_id = entry_id
                    break
            items.append(
                {
                    "id": ext_id(info),
                    "name": ext_name(info),
                    "enabled": ext_is_enabled(info),
                    "installed": True,
                    "error": ext_error(info),
                    "path": str(path),
                    "catalog": catalog_id,
                }
            )
        return items

    def catalog_view(self) -> list[dict[str, Any]]:
        installed = {item["catalog"]: item for item in self.installed() if item["catalog"]}
        view = []
        for entry in public_catalog():
            entry = dict(entry)
            match = installed.get(entry["id"])
            entry["install"] = (
                {
                    "installed": True,
                    "enabled": bool(match.get("enabled")),
                    "extension": match.get("id"),
                }
                if match
                else {"installed": False}
            )
            view.append(entry)
        return view

    def data(self) -> dict[str, Any]:
        return {"catalog": self.catalog_view(), "installed": self.installed()}

    # -- instalación ---------------------------------------------------------
    def install(self, entry_id: str) -> tuple[bool, str]:
        entry = _BY_ID.get(entry_id)
        if entry is None:
            return False, "Esa extensión no está en el catálogo."
        if self._busy is not None:
            return False, "Ya hay una instalación en curso. Espera a que termine."
        self._busy = entry_id
        self._stage = "release"
        self.state.emit(entry_id, "resolving", "Buscando la última versión…")
        request = QNetworkRequest(QUrl(API_URL.format(repo=entry["repo"])))
        request.setRawHeader(b"User-Agent", USER_AGENT.encode())
        request.setRawHeader(b"Accept", b"application/vnd.github+json")
        self._follow_redirects(request)
        reply = self._network.get(request)
        self._reply = reply
        reply.finished.connect(lambda r=reply: self._on_release(entry_id, r))
        return True, "Buscando la última versión…"

    def cancel(self) -> None:
        if self._busy is None:
            return
        entry_id = self._busy
        self._finish(entry_id, "cancelled", "Instalación cancelada.")
        if self._reply is not None:
            try:
                self._reply.abort()
            except RuntimeError:
                pass
        self._reply = None
        self._busy = None

    @staticmethod
    def _follow_redirects(request: QNetworkRequest) -> None:
        attribute = getattr(QNetworkRequest, "Attribute", None)
        policy = getattr(QNetworkRequest, "RedirectPolicy", None)
        if attribute is not None and policy is not None:
            redirect = getattr(attribute, "RedirectPolicyAttribute", None)
            no_less_safe = getattr(policy, "NoLessSafeRedirectPolicy", None)
            if redirect is not None and no_less_safe is not None:
                request.setAttribute(redirect, no_less_safe)

    def _finish(self, entry_id: str, status: str, message: str) -> None:
        self.state.emit(entry_id, status, message)
        if status in ("done", "error", "cancelled"):
            self.changed.emit()

    def _cleanup(self) -> None:
        reply = self._reply
        self._reply = None
        if reply is not None:
            reply.deleteLater()

    def _on_release(self, entry_id: str, reply) -> None:
        if self._busy != entry_id or self._stage != "release":
            reply.deleteLater()
            return
        url = ""
        try:
            payload = bytes(reply.readAll().data())
            status = reply.attribute(
                QNetworkRequest.Attribute.HttpStatusCodeAttribute
            )
            if status and int(status) >= 400:
                raise ValueError(f"HTTP {status}")
            data = json.loads(payload.decode("utf-8"))
            assets = data.get("assets") if isinstance(data, dict) else None
            if isinstance(assets, list):
                url = choose_asset(_BY_ID[entry_id], assets)
        except (ValueError, UnicodeDecodeError, KeyError, TypeError):
            url = ""
        reply.deleteLater()
        if not url:
            url = str(_BY_ID[entry_id].get("fallback") or "")
        if not url:
            self._busy = None
            self._finish(entry_id, "error", "No se encontró un paquete compatible.")
            return
        self._stage = "download"
        self._start_download(entry_id, url)

    def _start_download(self, entry_id: str, url: str) -> None:
        target = self.cache_dir() / f"{entry_id}.zip"
        self._target = target
        self.state.emit(
            entry_id, "downloading", "Descargando la última versión…"
        )
        request = QNetworkRequest(QUrl(url))
        request.setRawHeader(b"User-Agent", USER_AGENT.encode())
        self._follow_redirects(request)
        reply = self._network.get(request)
        self._reply = reply
        reply.downloadProgress.connect(
            lambda received, total, entry=entry_id: self.progress.emit(
                entry, int(received), int(total)
            )
        )
        reply.finished.connect(lambda r=reply: self._on_downloaded(entry_id, r))

    def _on_downloaded(self, entry_id: str, reply) -> None:
        if self._busy != entry_id or self._stage != "download":
            reply.deleteLater()
            return
        target = self._target
        error = reply.error()
        status = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        payload = bytes(reply.readAll().data())
        reply.deleteLater()
        self._reply = None
        # Ojo: los miembros de NetworkError son siempre «truthy» en PySide6,
        # incluso NoError. Hay que comparar con NoError explícitamente.
        if (
            error != QNetworkReply.NetworkError.NoError
            or (status and int(status) >= 400)
            or not payload
        ):
            self._busy = None
            self._stage = ""
            self._finish(
                entry_id,
                "error",
                f"No se pudo descargar la extensión ({status or 'sin conexión'}).",
            )
            return
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        except OSError as exc:
            self._busy = None
            self._stage = ""
            self._finish(entry_id, "error", f"No se pudo guardar el paquete: {exc}")
            return

        ok, message = validate_extension_zip(target)
        if not ok:
            try:
                target.unlink(missing_ok=True)
            except OSError:
                pass
            self._busy = None
            self._stage = ""
            self._finish(entry_id, "error", message)
            return

        self._stage = "install"
        self.state.emit(entry_id, "installing", "Instalando la extensión…")
        self.manager.installExtension(str(target))
        # Si Qt tarda o falla en emitir la señal, no dejamos la tienda bloqueada.
        QTimer.singleShot(60_000, lambda entry=entry_id: self._timeout(entry))

    def _timeout(self, entry_id: str) -> None:
        if self._busy == entry_id and self._stage == "install":
            self._busy = None
            self._stage = ""
            self._finish(
                entry_id,
                "error",
                "La instalación tardó demasiado. Revisa la página de extensiones.",
            )

    def _on_install_finished(self, info) -> None:
        path = Path(ext_path(info))
        folder = path.name
        matched = ""
        for entry in CATALOG:
            entry_id = str(entry["id"])
            if folder == entry_id or folder.startswith(entry_id + "_"):
                matched = entry_id
                break
        if not matched:
            # Instalación manual (archivo o carpeta): refrescar la UI.
            self.changed.emit()
            return
        if self._busy != matched:
            self.changed.emit()
            return
        self._busy = None
        self._stage = ""
        error = ext_error(info)
        if error or not ext_is_installed(info):
            self._finish(
                matched,
                "error",
                f"Qt rechazó la extensión: {error or 'manifiesto no válido'}.",
            )
        else:
            self._finish(matched, "done", f"«{ext_name(info)}» se instaló correctamente.")
        archive = self.cache_dir() / f"{matched}.zip"
        QTimer.singleShot(8000, lambda path=archive: path.unlink(missing_ok=True))
