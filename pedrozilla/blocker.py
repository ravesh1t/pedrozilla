"""Bloqueo básico de anuncios y rastreadores por dominio.

No pretende sustituir a uBlock Origin: es una lista corta y conservadora de
dominios de publicidad/analítica de terceros. Se puede ampliar con un archivo
`blocklist.txt` en el directorio de configuración (un dominio por línea).

El bloqueo se aplica solo a subrecursos: la navegación principal nunca se
bloquea, para que un dominio mal incluido no deje al usuario sin página.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWebEngineCore import (
    QWebEngineUrlRequestInfo,
    QWebEngineUrlRequestInterceptor,
)

#: Dominios de publicidad, analítica y seguimiento de terceros.
DEFAULT_BLOCKED_DOMAINS: frozenset[str] = frozenset(
    {
        "2mdn.net",
        "33across.com",
        "adform.net",
        "adnxs.com",
        "ads.linkedin.com",
        "adsafeprotected.com",
        "adsrvr.org",
        "ads-twitter.com",
        "amazon-adsystem.com",
        "amplitude.com",
        "an.yandex.ru",
        "analytics.tiktok.com",
        "analytics.twitter.com",
        "app-measurement.com",
        "bidswitch.net",
        "casalemedia.com",
        "chartbeat.com",
        "clarity.ms",
        "connect.facebook.net",
        "contextweb.com",
        "criteo.com",
        "criteo.net",
        "ct.pinterest.com",
        "doubleclick.net",
        "fullstory.com",
        "google-analytics.com",
        "googleadservices.com",
        "googlesyndication.com",
        "googletagmanager.com",
        "googletagservices.com",
        "heapanalytics.com",
        "hotjar.com",
        "hs-analytics.net",
        "inspectlet.com",
        "matomo.cloud",
        "mc.yandex.ru",
        "mixpanel.com",
        "moatads.com",
        "mouseflow.com",
        "nr-data.net",
        "openx.net",
        "outbrain.com",
        "parsely.com",
        "pixel.redditmedia.com",
        "pubmatic.com",
        "quantserve.com",
        "rubiconproject.com",
        "scorecardresearch.com",
        "segment.io",
        "sharethrough.com",
        "smartadserver.com",
        "statcounter.com",
        "taboola.com",
    }
)

#: Tipos de petición que nunca se bloquean (navegación de la página).
_NAVIGATION_TYPES = {
    "ResourceTypeMainFrame",
    "ResourceTypeSubFrame",
    "ResourceTypeNavigationPreloadMainFrame",
    "ResourceTypeNavigationPreloadSubFrame",
}


def load_user_domains(path: Path) -> set[str]:
    """Lee dominios extra del archivo del usuario; ignora comentarios y vacíos."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return set()
    domains: set[str] = set()
    for line in lines:
        line = line.split("#", 1)[0].strip().lower()
        if not line or " " in line or "/" in line:
            continue
        domains.add(line.lstrip("."))
    return domains


def host_matches(host: str, domains: set[str] | frozenset[str]) -> bool:
    """True si `host` es un dominio de la lista o un subdominio de uno."""
    host = (host or "").lower().strip(".")
    if not host:
        return False
    if host in domains:
        return True
    return any(host.endswith("." + domain) for domain in domains)


class TrackerInterceptor(QWebEngineUrlRequestInterceptor):
    """Interceptor de peticiones que bloquea dominios conocidos."""

    def __init__(
        self,
        enabled: bool = True,
        user_file: Path | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.enabled = bool(enabled)
        self.user_file = user_file
        self.domains = set(DEFAULT_BLOCKED_DOMAINS)
        self.reload()

    def reload(self) -> None:
        """Recarga la lista del usuario sin perder la lista integrada."""
        if self.user_file is not None:
            self.domains = set(DEFAULT_BLOCKED_DOMAINS) | load_user_domains(self.user_file)

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)

    def interceptRequest(self, info: QWebEngineUrlRequestInfo) -> None:  # noqa: N802
        if not self.enabled:
            return
        resource_type = getattr(info.resourceType(), "name", str(info.resourceType()))
        if resource_type in _NAVIGATION_TYPES:
            return
        if host_matches(info.requestUrl().host(), self.domains):
            info.block(True)
