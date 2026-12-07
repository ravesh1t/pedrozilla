"""Puente entre la página de nueva pestaña y el backend del navegador.

La nueva pestaña es HTML normal, así que no puede llamar a Python directamente.
Qt WebEngine expone este objeto por `QWebChannel` y el JavaScript lo usa como
`window.pedrozilla` (ver `newtab.py`).
"""
from __future__ import annotations

import json
from typing import Any

from PySide6.QtCore import QObject, Slot


class NewTabBridge(QObject):
    """Operaciones que la nueva pestaña puede pedirle al navegador."""

    def __init__(self, context, window=None, parent: QObject | None = None) -> None:
        # Con dueño, el puente vive exactamente lo que vive su pestaña. Antes no
        # tenía padre y la ventana sobrescribía la referencia al abrir otra
        # pestaña, dejando un QWebChannel apuntando a un objeto ya liberado.
        super().__init__(parent)
        self._context = context
        self._window = window

    # -- accesos rápidos ----------------------------------------------------
    @Slot(str, str, result=bool)
    def addShortcut(self, title: str, url: str) -> bool:
        return self._context.shortcuts.add(title, url)

    @Slot(str, result=bool)
    def removeShortcut(self, url: str) -> bool:
        return self._context.shortcuts.remove(url)

    @Slot("QStringList")
    def reorderShortcuts(self, urls: list[str]) -> None:
        self._context.shortcuts.reorder(list(urls))

    @Slot(result="QVariantList")
    def getShortcuts(self) -> list[dict[str, Any]]:
        return self._context.shortcuts.items()

    # -- marcadores e historial --------------------------------------------
    @Slot(str, str, result=bool)
    def toggleBookmark(self, title: str, url: str) -> bool:
        return self._context.bookmarks.toggle(title, url)

    @Slot(result="QVariantList")
    def getBookmarks(self) -> list[dict[str, Any]]:
        return self._context.bookmarks.items()

    @Slot(result="QVariantList")
    def getHistory(self) -> list[dict[str, Any]]:
        return self._context.history.entries()

    # -- nueva pestaña ------------------------------------------------------
    @Slot(result=str)
    def getNewTabPrefs(self) -> str:
        """Preferencias de la nueva pestaña, persistidas en settings.json."""
        prefs = self._context.settings.get("newtab_prefs", {})
        return json.dumps(prefs or {}, ensure_ascii=False)

    @Slot(str, result=bool)
    def setNewTabPrefs(self, payload: str) -> bool:
        """Guarda las preferencias de la nueva pestaña como JSON."""
        try:
            prefs = json.loads(payload or "{}")
        except (TypeError, ValueError):
            return False
        if not isinstance(prefs, dict):
            return False
        self._context.settings.set("newtab_prefs", prefs)
        return True

    @Slot(result=str)
    def getDashboard(self) -> str:
        """Estado del tablero de la nueva pestaña (notas, recordatorios, etc.)."""
        prefs = self._context.settings.get("newtab_prefs", {}) or {}
        return json.dumps(prefs.get("dashboard", {}), ensure_ascii=False)

    @Slot(str, result=bool)
    def setDashboard(self, payload: str) -> bool:
        """Guarda el tablero de la nueva pestaña en settings.json."""
        try:
            data = json.loads(payload or "{}")
        except (TypeError, ValueError):
            return False
        if not isinstance(data, dict):
            return False
        prefs = dict(self._context.settings.get("newtab_prefs", {}) or {})
        prefs["dashboard"] = data
        self._context.settings.set("newtab_prefs", prefs)
        return True

    @Slot(str)
    def search(self, query: str) -> None:
        window = self._window
        if window is not None:
            window.open_url(query, new_tab=False)

    @Slot(str)
    def openUrl(self, url: str) -> None:
        window = self._window
        if window is not None:
            window.open_url(url, new_tab=False)

    @Slot()
    def openSettings(self) -> None:
        window = self._window
        if window is not None:
            window.show_settings()

    @Slot()
    def openHistory(self) -> None:
        window = self._window
        if window is not None:
            window.show_history()

    @Slot()
    def openWorkspaces(self) -> None:
        window = self._window
        if window is not None:
            # Reutiliza el menú de espacios existente.
            menu = window._workspace_menu()
            menu.exec(window.mapToGlobal(window.rect().center()))

    # -- sugerencias --------------------------------------------------------
    @Slot(str, int, result="QStringList")
    def getSuggestions(self, query: str, limit: int = 6) -> list[str]:
        """Sugerencias sin conexión a partir del historial (y de los accesos)."""
        query = (query or "").strip().lower()
        if not query:
            return []
        found: list[str] = []
        for url in self._context.history.completions(query, limit):
            if url not in found:
                found.append(url)
        if len(found) < limit:
            for item in self._context.shortcuts.items():
                title = str(item.get("title", ""))
                url = str(item.get("url", ""))
                if query in title.lower() or query in url.lower():
                    if title and title not in found:
                        found.append(title)
                if len(found) >= limit:
                    break
        return found[:limit]
