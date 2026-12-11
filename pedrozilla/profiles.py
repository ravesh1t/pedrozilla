"""Perfiles locales de Pedrozilla (como los perfiles de Firefox).

Cada perfil guarda sus propios ajustes, historial, marcadores, sesión,
cookies, caché y extensiones. El perfil «Personal» (id ``default``) conserva
las rutas históricas para no migrar los datos de usuarios existentes; los
perfiles nuevos viven en subcarpetas ``profiles/<id>``.

El archivo ``profiles.json`` (en la carpeta de configuración raíz) es el
registro compartido por todos los perfiles: nombre, fecha de creación, último
uso y cuál se abre al arrancar. Cambiar de perfil en caliente no es seguro en
Qt WebEngine (el perfil de Chromium se fija al construir la ventana), así que
«abrir un perfil» lanza una instancia nueva del navegador con ``--profile``.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
import uuid
from pathlib import Path
from typing import Any

from PySide6.QtCore import QProcess, QStandardPaths

from .storage import (
    active_profile_paths,
    root_config_dir,
    root_data_dir,
    set_active_profile,
)

DEFAULT_PROFILE_ID = "default"
PROFILE_NAME_LIMIT = 48


def _profiles_dir() -> Path:
    return root_config_dir() / "profiles"


def profile_paths(profile_id: str) -> dict[str, Path]:
    """Rutas de configuración y datos de un perfil."""
    if profile_id == DEFAULT_PROFILE_ID:
        return {"config": root_config_dir(), "data": root_data_dir()}
    base = _profiles_dir() / profile_id
    return {"config": base / "config", "data": base / "data"}


def storage_name(profile_id: str) -> str:
    """Nombre del perfil de Qt WebEngine (su carpeta de cookies/caché)."""
    if profile_id == DEFAULT_PROFILE_ID:
        return "pedrozilla"
    return f"pedrozilla-{profile_id}"


def qt_storage_path(profile_id: str) -> Path:
    """Carpeta que Qt WebEngine usa para este perfil."""
    base = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppDataLocation
    )
    return Path(base) / "QtWebEngine" / storage_name(profile_id)


def _clean_name(name: str) -> str:
    text = " ".join(str(name or "").split()).strip()
    for char in ('/', "\\", ":", "*", "?", '"', "<", ">", "|"):
        text = text.replace(char, "")
    return text[:PROFILE_NAME_LIMIT]


class ProfileStore:
    """Registro de perfiles y operaciones de creación/edición/borrado."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path is not None else root_config_dir() / "profiles.json"
        self._data = self._load()
        self._ensure_default()
        self.save()

    # -- persistencia --------------------------------------------------------
    def _load(self) -> dict[str, Any]:
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, dict) and isinstance(data.get("profiles"), dict):
                return data
        except (OSError, ValueError):
            pass
        return {"version": 1, "default": DEFAULT_PROFILE_ID, "profiles": {}}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        try:
            with tmp.open("w", encoding="utf-8") as handle:
                json.dump(self._data, handle, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def _ensure_default(self) -> None:
        profiles = self._data.setdefault("profiles", {})
        default = profiles.get(DEFAULT_PROFILE_ID)
        if not isinstance(default, dict):
            profiles[DEFAULT_PROFILE_ID] = {
                "id": DEFAULT_PROFILE_ID,
                "name": "Personal",
                "created": 0,
                "last_used": 0,
                "legacy": True,
            }
        if not self.resolve(str(self._data.get("default") or "")):
            self._data["default"] = DEFAULT_PROFILE_ID

    # -- consultas -----------------------------------------------------------
    def profiles(self) -> dict[str, dict[str, Any]]:
        return {
            str(key): dict(value)
            for key, value in self._data.get("profiles", {}).items()
            if isinstance(value, dict)
        }

    def get(self, profile_id: str) -> dict[str, Any] | None:
        value = self._data.get("profiles", {}).get(profile_id)
        return dict(value) if isinstance(value, dict) else None

    def default_id(self) -> str:
        return str(self._data.get("default") or DEFAULT_PROFILE_ID)

    def default(self) -> dict[str, Any]:
        return self.get(self.default_id()) or self.get(DEFAULT_PROFILE_ID) or self.entries()[0]

    def resolve(self, key: str) -> dict[str, Any] | None:
        """Busca por id o por nombre (sin distinguir mayúsculas)."""
        key = str(key or "").strip()
        if not key:
            return None
        found = self.get(key)
        if found is not None:
            return found
        lowered = key.casefold()
        for profile in self.profiles().values():
            if str(profile.get("name", "")).casefold() == lowered:
                return profile
        return None

    def entries(self) -> list[dict[str, Any]]:
        """Perfiles ordenados: el predeterminado primero y luego por creación."""
        default = self.default_id()
        values = list(self.profiles().values())
        values.sort(
            key=lambda item: (
                str(item.get("id")) != default,
                float(item.get("created") or 0),
                str(item.get("name", "")).casefold(),
            )
        )
        return values

    def as_dict(self, current_id: str | None = None) -> dict[str, Any]:
        default = self.default_id()
        items = []
        for profile in self.entries():
            profile_id = str(profile.get("id"))
            paths = profile_paths(profile_id)
            items.append(
                {
                    "id": profile_id,
                    "name": str(profile.get("name") or profile_id),
                    "created": int(profile.get("created") or 0),
                    "last_used": int(profile.get("last_used") or 0),
                    "default": profile_id == default,
                    "current": profile_id == current_id,
                    "legacy": bool(profile.get("legacy")),
                    "config": str(paths["config"]),
                    "data": str(paths["data"]),
                    "storage": str(qt_storage_path(profile_id)),
                }
            )
        return {"current": current_id, "default": default, "profiles": items}

    # -- mutaciones ----------------------------------------------------------
    def touch(self, profile_id: str) -> None:
        profile = self.get(profile_id)
        if profile is None:
            return
        profile["last_used"] = int(time.time())
        self._data["profiles"][profile_id] = profile
        self.save()

    def _unique_name(self, name: str, ignore_id: str | None = None) -> str:
        candidate = _clean_name(name)
        if not candidate:
            raise ValueError("El nombre del perfil no puede estar vacío.")
        existing = {
            str(profile.get("name", "")).casefold()
            for profile_id, profile in self.profiles().items()
            if profile_id != ignore_id
        }
        if candidate.casefold() not in existing:
            return candidate
        index = 2
        while True:
            suffix = f" {index}"
            trimmed = candidate[: PROFILE_NAME_LIMIT - len(suffix)].rstrip()
            proposal = f"{trimmed}{suffix}"
            if proposal.casefold() not in existing:
                return proposal
            index += 1

    def create(self, name: str) -> dict[str, Any]:
        profile_id = f"p-{uuid.uuid4().hex[:10]}"
        profile = {
            "id": profile_id,
            "name": self._unique_name(name),
            "created": int(time.time()),
            "last_used": 0,
        }
        self._data["profiles"][profile_id] = profile
        paths = profile_paths(profile_id)
        paths["config"].mkdir(parents=True, exist_ok=True)
        paths["data"].mkdir(parents=True, exist_ok=True)
        self.save()
        return dict(profile)

    def rename(self, profile_id: str, name: str) -> dict[str, Any]:
        profile = self.get(profile_id)
        if profile is None:
            raise KeyError("El perfil no existe.")
        profile["name"] = self._unique_name(name, ignore_id=profile_id)
        self._data["profiles"][profile_id] = profile
        self.save()
        return dict(profile)

    def delete(self, profile_id: str, current_id: str | None = None) -> None:
        profile = self.get(profile_id)
        if profile is None:
            raise KeyError("El perfil no existe.")
        if profile_id == DEFAULT_PROFILE_ID:
            raise ValueError("El perfil Personal es el perfil del sistema y no se puede borrar.")
        if current_id and profile_id == current_id:
            raise ValueError("No se puede borrar el perfil que está en uso.")
        self._data["profiles"].pop(profile_id, None)
        if self.default_id() == profile_id:
            self._data["default"] = DEFAULT_PROFILE_ID
        self.save()
        for path in (
            profile_paths(profile_id)["config"],
            profile_paths(profile_id)["data"],
            qt_storage_path(profile_id),
        ):
            shutil.rmtree(path, ignore_errors=True)

    def set_default(self, profile_id: str) -> None:
        if self.get(profile_id) is None:
            raise KeyError("El perfil no existe.")
        self._data["default"] = profile_id
        self.save()

    def launch(self, profile_id: str) -> bool:
        """Abre el perfil en una instancia nueva del navegador."""
        if self.get(profile_id) is None:
            return False
        self.touch(profile_id)
        args = ["--profile", profile_id]
        if not getattr(sys, "frozen", False):
            args = ["-m", "pedrozilla", *args]
        return QProcess.startDetached(sys.executable, args)


#: Perfil activo en este proceso (lo fija main.py al arrancar).
_CURRENT: dict[str, Any] | None = None


def activate(profile: dict[str, Any]) -> None:
    """Marca un perfil como activo y ajusta las rutas de almacenamiento."""
    global _CURRENT
    profile_id = str(profile.get("id") or DEFAULT_PROFILE_ID)
    paths = profile_paths(profile_id)
    if profile_id == DEFAULT_PROFILE_ID:
        set_active_profile(None, None)
    else:
        set_active_profile(paths["config"], paths["data"])
    _CURRENT = {
        "id": profile_id,
        "name": str(profile.get("name") or profile_id),
        "storage": storage_name(profile_id),
    }


def current() -> dict[str, Any]:
    """Perfil activo (o el predeterminado si main.py aún no lo fijó)."""
    if _CURRENT is not None:
        return dict(_CURRENT)
    return {"id": DEFAULT_PROFILE_ID, "name": "Personal", "storage": storage_name(DEFAULT_PROFILE_ID)}


def current_paths() -> dict[str, str]:
    return active_profile_paths()
