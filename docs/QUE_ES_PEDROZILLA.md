# ¿Qué es Pedrozilla?

## Resumen
**Pedrozilla** es un navegador web de escritorio, ligero y privado, hecho en **Python** con **PySide6 / Qt WebEngine (Chromium)**. Tiene interfaz propia, no usa cuentas, no incluye telemetría y guarda los datos localmente en tu equipo.

## Qué ofrece
- **Navegación normal:** pestañas, barra de direcciones (omnibox), atrás/adelante/recargar, buscador en página, zoom, pantalla completa.
- **Pestañas útiles:** grupos, fijar/silenciar, vista dividida, buscador de pestañas (`Ctrl+Shift+A`) y reapertura de pestañas cerradas.
- **Espacios de trabajo:** conjuntos de pestañas/grupos separados (por ejemplo Personal/Trabajo).
- **Privacidad:** ventanas privadas, bloqueo básico de rastreadores, centro de privacidad por sitio, limpieza de datos y sin telemetría.
- **Herramientas:** marcadores (importar/exportar HTML/JSON), historial, descargas, modo lectura, Picture in Picture, DevTools e imprimir/guardar PDF.
- **Personalización:** temas (claro/oscuro/clásico/moderno), página de nueva pestaña con accesos/notas, y ajustes locales.
- **Actualizaciones:** comprobación manual y automática opcional contra las releases de GitHub (solo avisa).

## Datos y privacidad
- No envía datos a servidores propios.
- Configuración, historial, marcadores y sesión se guardan en carpetas locales del usuario.
- La comprobación de actualizaciones consulta GitHub solo si está activada.

## Requisitos básicos
- Python 3.10+ para ejecutar desde código.
- PySide6 (Qt WebEngine).
- Linux o Windows.

## Colaboración / compatibilidad
Pedrozilla funciona en **LucaX OS**.  
Mención y agradecimiento al proyecto: [LucaX OS](https://github.com/LucaMac586/LucaX-OS) por la colaboración/compatibilidad.

## Estado del proyecto
- Versión actual: `1.2.0` (definida en `pedrozilla/__init__.py`).
- Licencia: MIT.
- Repositorio: https://github.com/ravesh1t/pedrozilla
